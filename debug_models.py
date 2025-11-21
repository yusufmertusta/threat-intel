import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    logger.info("Importing models...")
    from backend.shared.models import ThreatLog, Settings, CustomList, AggregatedIOC, User
    logger.info("Models imported successfully.")
    
    logger.info("Importing On-Prem API...")
    from backend.onprem.api import router as onprem_router
    logger.info("On-Prem API imported.")
    
    logger.info("Importing Cloud API...")
    from backend.cloud.api import router as cloud_router
    logger.info("Cloud API imported.")
    
except Exception as e:
    logger.error(f"Error: {e}")
    import traceback
    traceback.print_exc()
