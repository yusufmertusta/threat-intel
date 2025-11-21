"""
Minimal On-Prem API for testing without model validation issues
"""
from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlmodel import Session, select
from backend.onprem.database import get_session, create_db_and_tables
from backend.shared.models import ThreatLog, User
from backend.shared.auth import create_access_token, get_password_hash, verify_password
from datetime import timedelta
import uvicorn

app = FastAPI(title="Test On-Prem")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@app.on_event("startup")
def startup():
    create_db_and_tables()

@app.post("/auth/register")
def register(username: str, password: str, session: Session = Depends(get_session)):
    existing = session.exec(select(User).where(User.username == username)).first()
    if existing:
        return {"error": "User exists"}
    
    user = User(username=username, hashed_password=get_password_hash(password), role="admin")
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

@app.get("/dashboard/stats")
def get_stats(session: Session = Depends(get_session)):
    from sqlmodel import func
    total = session.exec(select(func.count(ThreatLog.id))).one()
    return {"total_logs": total}

@app.get("/test")
def test():
    return {"message": "On-Prem test server running"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9000)
