"""
Minimal test to find problematic endpoint
"""
from fastapi import FastAPI, APIRouter, Depends
from sqlmodel import Session
from backend.onprem.database import get_session

app = FastAPI()
router = APIRouter()

# Test 1: Basic endpoint
@router.get("/test1")
def test1():
    return {"test": 1}

# Test 2: With session
@router.get("/test2")
def test2(session: Session = Depends(get_session)):
    return {"test": 2}

# Test 3: Import Settings and return it
@router.get("/test3")
def test3(session: Session = Depends(get_session)):
    from backend.shared.models import Settings
    from sqlmodel import select
    settings = session.exec(select(Settings)).first()
    if not settings:
        settings = Settings()
    return settings

# Test 4: Dict instead of Settings
@router.get("/test4")
def test4(settings_data: dict, session: Session = Depends(get_session)):
    return settings_data

print("Creating router...")
app.include_router(router)
print("✓ Router created successfully - ALL TESTS PASSED")
