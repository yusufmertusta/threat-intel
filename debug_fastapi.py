import sys
import logging
import traceback

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

try:
    logger.info("=" * 60)
    logger.info("DETAILED DEBUG - FastAPI Startup Issue")
    logger.info("=" * 60)
    
    logger.info("\n1. Checking Pydantic and SQLModel compatibility...")
    import pydantic
    import sqlmodel
    import fastapi
    
    logger.info(f"   FastAPI: {fastapi.__version__}")
    logger.info(f"   Pydantic: {pydantic.__version__}")
    logger.info(f"   SQLModel: {sqlmodel.__version__}")
    
    logger.info("\n2. Importing shared models...")
    from backend.shared.models import Settings, User, ThreatLog
    logger.info("   ✓ Models imported successfully")
    
    logger.info("\n3. Testing Settings model instantiation...")
    settings = Settings()
    logger.info(f"   ✓ Settings instance created: {type(settings)}")
    
    logger.info("\n4. Testing Pydantic schema generation...")
    try:
        schema = Settings.model_json_schema()
        logger.info(f"   ✓ JSON Schema generated ({len(schema)} keys)")
    except Exception as e:
        logger.error(f"   ✗ JSON Schema failed: {e}")
    
    logger.info("\n5. Importing FastAPI and creating router...")
    from fastapi import APIRouter
    router = APIRouter()
    logger.info("   ✓ Router created")
    
    logger.info("\n6. Testing endpoint with Settings return type...")
    
    @router.get("/test-settings")
    def get_test_settings() -> Settings:
        return Settings()
    
    logger.info("   ✓ Endpoint with Settings return type defined")
    
    logger.info("\n7. Creating FastAPI app and including router...")
    from fastapi import FastAPI
    app = FastAPI()
    app.include_router(router)
    logger.info("   ✓ Router included in app")
    
    logger.info("\n8. Importing actual On-Prem API...")
    from backend.onprem.api import router as onprem_router
    logger.info("   ✓ On-Prem API imported successfully")
    
    logger.info("\n9. Creating main app with On-Prem router...")
    app2 = FastAPI()
    app2.include_router(onprem_router)
    logger.info("   ✓ On-Prem router included successfully")
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ ALL CHECKS PASSED - No errors detected!")
    logger.info("=" * 60)
    
except Exception as e:
    logger.error("\n" + "=" * 60)
    logger.error("✗ ERROR DETECTED:")
    logger.error("=" * 60)
    logger.error(f"\nError Type: {type(e).__name__}")
    logger.error(f"Error Message: {str(e)}")
    logger.error("\nFull Traceback:")
    logger.error(traceback.format_exc())
    logger.error("=" * 60)
    sys.exit(1)
