from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select, func
from typing import List, Dict, Any
from datetime import datetime, timedelta
from fastapi.responses import JSONResponse

from backend.cloud.database import get_session
from backend.shared.models import AggregatedIOC, IOCType, FalsePositiveReport, FalsePositiveStatus, OSINTSource, CustomList, ListType, User
from backend.shared.auth import get_password_hash, verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from backend.cloud.stix_export import generate_stix_bundle

router = APIRouter()

@router.post("/auth/register")
def register(username: str, password: str, role: str = "cloud_admin", session: Session = Depends(get_session)):
    # Check if user exists
    existing_user = session.exec(select(User).where(User.username == username)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Create user with hashed password
    user = User(
        username=username,
        hashed_password=get_password_hash(password),
        role=role
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"status": "registered", "username": user.username}

@router.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- Ingestion ---

@router.post("/ingest")
def ingest_data(data: List[dict], session: Session = Depends(get_session)):
    """
    Ingests ThreatLogs from On-Prem and aggregates them into AggregatedIOCs.
    """
    count = 0
    for log in data:
        # Extract IOC (IP or Domain)
        # Simplified logic: assume 'threat_id_name' contains the IOC or 'source_ip' is the IOC
        # For this system, let's assume we are aggregating Source IPs that are malicious
        
        ioc_value = log.get("source_ip")
        if not ioc_value:
            continue
            
        # Check if exists
        existing = session.exec(select(AggregatedIOC).where(AggregatedIOC.ioc_value == ioc_value)).first()
        
        if existing:
            existing.last_seen = datetime.utcnow()
            # Update reputation (simple increment for now)
            existing.reputation_score = min(existing.reputation_score + 5, 100)
            session.add(existing)
        else:
            new_ioc = AggregatedIOC(
                ioc_value=ioc_value,
                ioc_type=IOCType.IP, # Defaulting to IP for now
                first_seen=datetime.utcnow(),
                last_seen=datetime.utcnow(),
                reputation_score=50, # Initial score
                sources="On-Prem Collector"
            )
            session.add(new_ioc)
        count += 1
    
    session.commit()
    return {"status": "received", "processed_count": count}

# --- Dashboard ---

@router.get("/dashboard/stats")
def get_stats(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    total_iocs = session.exec(select(func.count(AggregatedIOC.id))).one()
    
    # Mock On-Prem instances count (in real app, we'd track registered agents)
    onprem_instances = 12 
    
    osint_sources = session.exec(select(func.count(OSINTSource.id))).one()
    
    fp_queue = session.exec(select(func.count(FalsePositiveReport.id)).where(FalsePositiveReport.status == FalsePositiveStatus.PENDING)).one()

    return {
        "total_iocs": total_iocs,
        "onprem_instances": onprem_instances,
        "osint_sources": osint_sources,
        "fp_queue": fp_queue
    }

@router.get("/dashboard/charts/{chart_type}")
def get_chart_data(chart_type: str, current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    # Mock data for charts
    if chart_type == "attack_type":
        return [
            {"name": "Malware", "value": 400},
            {"name": "Phishing", "value": 300},
            {"name": "DDoS", "value": 300},
            {"name": "Ransomware", "value": 200},
        ]
    elif chart_type == "severity":
        return [
            {"name": "Critical", "value": 100},
            {"name": "High", "value": 300},
            {"name": "Medium", "value": 200},
            {"name": "Low", "value": 150},
        ]
    return []

@router.get("/intelligence/export")
def export_intelligence(format: str = "json", current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    iocs = session.exec(select(AggregatedIOC)).all()
    
    if format.lower() == "stix":
        bundle = generate_stix_bundle(iocs)
        return JSONResponse(content=bundle, media_type="application/stix+json")
        
    return iocs

# --- False Positives ---

@router.get("/false-positive")
def get_false_positives(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    return session.exec(select(FalsePositiveReport).order_by(FalsePositiveReport.reported_at.desc())).all()

@router.post("/false-positive")
def report_false_positive(
    ioc_value: str,
    customer_id: str,
    reason: str,
    current_user: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    report = FalsePositiveReport(
        ioc_value=ioc_value,
        customer_id=customer_id,
        reason=reason,
        status=FalsePositiveStatus.PENDING
    )
    session.add(report)
    session.commit()
    session.refresh(report)
    return {"status": "reported", "id": report.id}

@router.put("/false-positive/{report_id}")
def update_false_positive_status(report_id: int, status: FalsePositiveStatus, admin_notes: str = None, current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    report = session.get(FalsePositiveReport, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    report.status = status
    if admin_notes:
        report.admin_notes = admin_notes
        
    session.add(report)
    session.commit()
    session.refresh(report)
    
    # If approved, we might want to remove the IOC from AggregatedIOC
    if status == FalsePositiveStatus.APPROVED:
        # Logic to remove IOC
        pass
        
    return report

# --- OSINT Sources ---

@router.get("/osint/sources")
def get_osint_sources(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    sources = session.exec(select(OSINTSource)).all()
    if not sources:
        # Seed default sources if empty
        defaults = [
            OSINTSource(name="AbuseIPDB", type="Paid", status="Active", ioc_count=12450),
            OSINTSource(name="AlienVault OTX", type="Free", status="Active", ioc_count=34567),
            OSINTSource(name="Threat Fox", type="Free", status="Active", ioc_count=8934),
            OSINTSource(name="VirusTotal", type="Paid", status="Active", ioc_count=15678),
        ]
        for s in defaults:
            session.add(s)
        session.commit()
        sources = session.exec(select(OSINTSource)).all()
    return sources

# --- Cloud Custom Lists ---

@router.get("/lists/custom")
def get_cloud_custom_lists(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    # Cloud only has Blacklists usually, but reusing model
    return session.exec(select(CustomList).where(CustomList.list_type == ListType.BLACKLIST)).all()

@router.post("/lists/custom")
def add_cloud_custom_list_item(
    customer_id: str,
    ioc_value: str,
    description: str = None,
    current_user: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    item = CustomList(
        customer_id=customer_id,
        list_type=ListType.BLACKLIST,  # Force blacklist for cloud custom
        ioc_value=ioc_value,
        description=description,
        shared_with_cloud=False
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item.model_dump()

@router.delete("/lists/custom/{item_id}")
def delete_cloud_custom_list_item(item_id: int, current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    item = session.get(CustomList, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return {"status": "deleted"}
