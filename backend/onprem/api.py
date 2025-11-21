from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select, func
from typing import List
from datetime import datetime, timedelta
import requests

from backend.onprem.database import get_session
from backend.shared.models import ThreatLog, Severity, Settings, CustomList, ListType, User
from backend.shared.auth import get_current_user, get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from backend.onprem.firewall_client import MockFirewallClient
from backend.onprem.tunnel import tunnel_manager

router = APIRouter()

# --- Authentication ---

@router.post("/auth/register")
def register(username: str, password: str, role: str = "admin", session: Session = Depends(get_session)):
    # Check if user exists
    existing_user = session.exec(select(User).where(User.username == username)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Hash password and create user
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

# --- Dashboard ---


@router.get("/dashboard/stats")
def get_stats(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    total_logs = session.exec(select(func.count(ThreatLog.id))).one()
    
    # Last 24h logs
    last_24h = datetime.utcnow() - timedelta(hours=24)
    logs_24h = session.exec(select(func.count(ThreatLog.id)).where(ThreatLog.log_datetime >= last_24h)).one()
    
    # Threats detected (Severity High/Critical)
    threats_count = session.exec(select(func.count(ThreatLog.id)).where(
        (ThreatLog.severity == Severity.CRITICAL) | (ThreatLog.severity == Severity.HIGH)
    )).one()
    
    # Unique countries
    unique_countries = session.exec(select(func.count(func.distinct(ThreatLog.source_country)))).one()

    return {
        "total_logs": total_logs,
        "logs_24h": logs_24h,
        "threats_detected": threats_count,
        "unique_countries": unique_countries,
        "last_cloud_sync": datetime.utcnow() # Mock for now
    }

@router.get("/dashboard/charts/severity")
def get_severity_chart(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    results = session.exec(select(ThreatLog.severity, func.count(ThreatLog.id)).group_by(ThreatLog.severity)).all()
    return [{"name": r[0].title(), "value": r[1]} for r in results]

@router.get("/dashboard/charts/attack_type")
def get_attack_type_chart(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    results = session.exec(select(ThreatLog.type, func.count(ThreatLog.id)).group_by(ThreatLog.type)).all()
    return [{"name": r[0], "value": r[1]} for r in results]

@router.get("/dashboard/charts/country")
def get_country_chart(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    results = session.exec(select(ThreatLog.source_country, func.count(ThreatLog.id)).group_by(ThreatLog.source_country)).all()
    # Filter out None countries and limit to top 5 + Others
    data = [{"name": r[0] or "Unknown", "value": r[1]} for r in results]
    data.sort(key=lambda x: x["value"], reverse=True)
    if len(data) > 5:
        others_count = sum(item["value"] for item in data[5:])
        data = data[:5]
        data.append({"name": "Others", "value": others_count})
    return data

@router.get("/dashboard/charts/log_volume")
def get_log_volume_chart(period: str = "daily", current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    # Simplified logic for MVP: Return last 7 days daily counts
    end_date = datetime.utcnow()
    data = []
    for i in range(6, -1, -1):
        day_start = end_date - timedelta(days=i)
        day_start = day_start.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        count = session.exec(select(func.count(ThreatLog.id)).where(
            (ThreatLog.log_datetime >= day_start) & (ThreatLog.log_datetime < day_end)
        )).one()
        
        data.append({"name": day_start.strftime("%a"), "logs": count})
    return data

@router.get("/dashboard/top_attacks")
def get_top_attacks(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    # Group by threat_id_name
    results = session.exec(select(ThreatLog.threat_id_name, func.count(ThreatLog.id)).group_by(ThreatLog.threat_id_name).order_by(func.count(ThreatLog.id).desc()).limit(5)).all()
    return [{"attackId": r[0] or "Unknown", "name": r[0] or "Unknown", "count": r[1]} for r in results]

# --- Settings ---

@router.get("/settings")
def get_settings(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    settings = session.exec(select(Settings)).first()
    if not settings:
        # Create default settings
        settings = Settings()
        session.add(settings)
        session.commit()
        session.refresh(settings)
    return settings.model_dump()  # Convert to dict for Pydantic v2

@router.post("/settings")
def update_settings(settings_data: dict, current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    settings = session.exec(select(Settings)).first()
    if not settings:
        settings = Settings()
    
    # Update only provided fields
    for field, value in settings_data.items():
        if hasattr(settings, field) and value is not None:
            setattr(settings, field, value)
    
    session.add(settings)
    session.commit()
    session.refresh(settings)
    return settings.model_dump()  # Convert to dict for Pydantic v2

# --- Custom Lists ---

@router.get("/lists/custom")
def get_custom_list_items(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    items = session.exec(select(CustomList).order_by(CustomList.created_at.desc())).all()
    return [item.model_dump() for item in items]

@router.post("/lists/custom")
def add_custom_list_item(
    customer_id: str,
    list_type: str,
    ioc_value: str,
    description: str = None,
    current_user: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    from backend.shared.models import ListType as LT
    item = CustomList(
        customer_id=customer_id,
        list_type=LT.BLACKLIST if list_type.lower() == "blacklist" else LT.WHITELIST,
        ioc_value=ioc_value,
        description=description,
        shared_with_cloud=False
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item.model_dump()

@router.delete("/lists/custom/{item_id}")
def delete_custom_list_item(item_id: int, current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    item = session.get(CustomList, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return {"status": "deleted"}

# --- EDL ---

@router.get("/edl/{list_type}.txt")
def get_edl(list_type: str, session: Session = Depends(get_session)):
    """
    Returns a text list of IPs/Domains for Firewalls to consume.
    Checks settings to see if this list is enabled.
    """
    settings = session.exec(select(Settings)).first()
    if not settings:
        settings = Settings() # Defaults

    # Check if enabled
    enabled = False
    if list_type == "iplist" and settings.edl_iplist: enabled = True
    elif list_type == "domainlist" and settings.edl_domainlist: enabled = True
    elif list_type == "usomip" and settings.edl_usomip: enabled = True
    elif list_type == "CustomBlackList" and settings.edl_custom_blacklist: enabled = True
    elif list_type == "CustomWhiteList" and settings.edl_custom_whitelist: enabled = True
    
    if not enabled:
        return "" # Return empty if disabled or unknown type

    # For Custom Lists, we filter by type from DB
    # For others (iplist, domainlist, usomip), in a real app we would fetch from those specific tables/files.
    # For MVP/Demo, we will map CustomBlackList/WhiteList to DB and others to empty or mock.
    
    content = ""
    if list_type == "CustomBlackList":
        items = session.exec(select(CustomList).where(CustomList.list_type == ListType.BLACKLIST)).all()
        content = "\n".join([item.ioc_value for item in items])
    elif list_type == "CustomWhiteList":
        items = session.exec(select(CustomList).where(CustomList.list_type == ListType.WHITELIST)).all()
        content = "\n".join([item.ioc_value for item in items])
    else:
        # Mock content for other lists if enabled
        content = f"# {list_type} is enabled but empty in MVP"

    return content

@router.get("/firewall/stats")
def get_firewall_stats(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    # In a real app, we would initialize the client with credentials from Settings
    client = MockFirewallClient()
    
    stats = {
        "edl_iplist_hits": client.get_hit_counts("EDL-IP-List"),
        "edl_domainlist_hits": client.get_hit_counts("EDL-Domain-List"),
        "edl_custom_blacklist_hits": client.get_hit_counts("EDL-Custom-Blacklist"),
    }
    return stats

@router.post("/sync")
def trigger_sync(session: Session = Depends(get_session)):
    """
    Triggers synchronization of ThreatLogs to the Cloud via SSH Tunnel.
    """
    # Ensure tunnel is active
    if not tunnel_manager._tunnel or not tunnel_manager._tunnel.is_active:
        tunnel_manager.start()
        
    local_port = tunnel_manager.get_local_bind_port()
    if not local_port:
        return {"status": "error", "details": "SSH Tunnel not active. Check settings."}

    # Fetch unsynced logs (For MVP, we just fetch last 50 logs)
    # In production, we would have a 'synced' flag on ThreatLog
    logs = session.exec(select(ThreatLog).order_by(ThreatLog.id.desc()).limit(50)).all()
    
    if not logs:
        return {"status": "success", "details": "No logs to sync."}
        
    payload = [log.dict() for log in logs]
    
    # Send to Cloud via Tunnel
    cloud_url = f"http://127.0.0.1:{local_port}/ingest"
    try:
        response = requests.post(cloud_url, json=payload, timeout=10)
        response.raise_for_status()
        return {"status": "success", "details": f"Synced {len(logs)} logs.", "cloud_response": response.json()}
    except Exception as e:
        return {"status": "error", "details": f"Sync failed: {str(e)}"}
