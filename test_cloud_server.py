"""
Minimal Cloud API for testing without model validation issues
"""
from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlmodel import Session, select
from backend.cloud.database import get_session, create_db_and_tables
from backend.shared.models import AggregatedIOC, IOCType, User
from backend.shared.auth import create_access_token, get_password_hash, verify_password
from datetime import datetime, timedelta
import uvicorn

app = FastAPI(title="Test Cloud")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@app.on_event("startup")
def startup():
    create_db_and_tables()

@app.post("/auth/register")
def register(username: str, password: str, session: Session = Depends(get_session)):
    existing = session.exec(select(User).where(User.username == username)).first()
    if existing:
        return {"error": "User exists"}
    
    user = User(username=username, hashed_password=get_password_hash(password), role="cloud_admin")
    session.add(user)
    session.commit()
    return {"status": "registered"}

@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        return {"error": "Invalid credentials"}
    
    token = create_access_token(data={"sub": user.username}, expires_delta=timedelta(minutes=60))
    return {"access_token": token, "token_type": "bearer"}

@app.post("/ingest")
def ingest(data: list, session: Session = Depends(get_session)):
    count = 0
    for log in data:
        ip = log.get("source_ip")
        if not ip:
            continue
        
        existing = session.exec(select(AggregatedIOC).where(AggregatedIOC.ioc_value == ip)).first()
        if existing:
            existing.last_seen = datetime.utcnow()
            existing.reputation_score = min(existing.reputation_score + 5, 100)
            session.add(existing)
        else:
            ioc = AggregatedIOC(
                ioc_value=ip,
                ioc_type=IOCType.IP,
                first_seen=datetime.utcnow(),
                last_seen=datetime.utcnow(),
                reputation_score=50,
                sources="On-Prem"
            )
            session.add(ioc)
        count += 1
    
    session.commit()
    return {"status": "received", "processed_count": count}

@app.get("/intelligence/export")
def export_intel(session: Session = Depends(get_session)):
    iocs = session.exec(select(AggregatedIOC)).all()
    return [{"ioc_value": ioc.ioc_value, "ioc_type": ioc.ioc_type, "reputation_score": ioc.reputation_score} for ioc in iocs]

@app.get("/test")
def test():
    return {"message": "Cloud test server running"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9001)
