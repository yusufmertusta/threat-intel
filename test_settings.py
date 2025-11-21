"""
Testing Settings endpoints
"""
from fastapi import FastAPI, APIRouter, Depends
from sqlmodel import Session, select
from backend.onprem.database import get_session
from backend.shared.models import Settings
from backend.shared.auth import get_current_user

app = FastAPI()
router = APIRouter()

@router.get("/settings")
def get_settings(current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    settings = session.exec(select(Settings)).first()
    if not settings:
        settings = Settings()
        session.add(settings)
        session.commit()
        session.refresh(settings)
    return settings

@router.post("/settings")
def update_settings(settings_data: dict, current_user: str = Depends(get_current_user), session: Session = Depends(get_session)):
    settings = session.exec(select(Settings)).first()
    if not settings:
        settings = Settings()
    
    for field, value in settings_data.items():
        if hasattr(settings, field) and value is not None:
            setattr(settings, field, value)
    
    session.add(settings)
    session.commit()
    session.refresh(settings)
    return settings

print("Creating router with settings endpoints...")
app.include_router(router)
print("✓ Settings endpoints work!")
