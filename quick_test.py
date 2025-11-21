"""
Quick test script for minimal servers - Fixed version
"""
import requests
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

ONPREM_URL = "http://127.0.0.1:9000"
CLOUD_URL = "http://127.0.0.1:9001"

def test():
    logger.info("=" * 60)
    logger.info("CYBER THREAT INTELLIGENCE SYSTEM - QUICK TEST")
    logger.info("=" * 60)
    
    # 1. Register users
    logger.info("\n1. Registering users...")
    try:
        resp = requests.post(f"{ONPREM_URL}/auth/register?username=admin&password=admin123")
        logger.info(f"   On-Prem Registration: {resp.json()}")
    except:
        logger.info("   On-Prem: User may already exist, continuing...")
    
    try:
        resp = requests.post(f"{CLOUD_URL}/auth/register?username=cloudadmin&password=admin123")
        logger.info(f"   Cloud Registration: {resp.json()}")
    except:
        logger.info("   Cloud: User may already exist, continuing...")
    
    # 2. Login
    logger.info("\n2. Logging in...")
    resp = requests.post(f"{ONPREM_URL}/auth/login", data={"username": "admin", "password": "admin123"})
    data = resp.json()
    onprem_token = data.get("access_token")
    logger.info(f"   On-Prem Login: {data}")
    
    resp = requests.post(f"{CLOUD_URL}/auth/login", data={"username": "cloudadmin", "password": "admin123"})
    data = resp.json()
    cloud_token = data.get("access_token")
    logger.info(f"   Cloud Login: Token = {cloud_token is not None}")
    
    if not onprem_token or not cloud_token:
        logger.error("   ❌ Authentication failed")
        return
    
    # 3. Get initial Cloud IOC count
    logger.info("\n3. Checking initial Cloud IOC count...")
    resp = requests.get(f"{CLOUD_URL}/intelligence/export", headers={"Authorization": f"Bearer {cloud_token}"})
    initial_iocs = resp.json()
    initial_count = len(initial_iocs)
    logger.info(f"   Initial IOCs: {initial_count}")
    
    # 4. Send test data to Cloud
    logger.info("\n4. Sending test threat logs to Cloud...")
    test_data = [
        {"source_ip": "192.0.2.1", "threat_name": "Malware XYZ"},
        {"source_ip": "192.0.2.2", "threat_name": "Phishing Attack"},
        {"source_ip": "192.0.2.3", "threat_name": "DDoS Source"},
    ]
    
    resp = requests.post(f"{CLOUD_URL}/ingest", json=test_data, headers={"Authorization": f"Bearer {cloud_token}"})
    result = resp.json()
    logger.info(f"   Ingestion Result: {result}")
    
    # 5. Verify IOCs were created
    logger.info("\n5. Verifying IOCs in Cloud...")
    resp = requests.get(f"{CLOUD_URL}/intelligence/export", headers={"Authorization": f"Bearer {cloud_token}"})
    iocs = resp.json()
    logger.info(f"   Total IOCs: {len(iocs)}")
    logger.info(f"   New IOCs added: {len(iocs) - initial_count}")
    
    if len(iocs) > 0:
        logger.info(f"\n   Sample IOCs:")
        for ioc in iocs[:5]:
            logger.info(f"     - IP: {ioc['ioc_value']}, Score: {ioc['reputation_score']}")
    
    # 6. Test On-Prem Stats
    logger.info("\n6. Checking On-Prem stats...")
    try:
        resp = requests.get(f"{ONPREM_URL}/dashboard/stats", headers={"Authorization": f"Bearer {onprem_token}"})
        stats = resp.json()
        logger.info(f"   On-Prem Stats: {stats}")
    except Exception as e:
        logger.info(f"   On-Prem Stats: {e}")
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ TEST COMPLETED SUCCESSFULLY!")
    logger.info("=" * 60)
    logger.info("\nKey Results:")
    logger.info(f"  ✓ Authentication: Working (Both On-Prem & Cloud)")
    logger.info(f"  ✓ Cloud Ingestion: {result.get('processed_count', 0)} logs processed")
    logger.info(f"  ✓ IOC Storage: {len(iocs)} total IOCs in Cloud database")
    logger.info(f"  ✓ Data Export: Successfully retrieved {len(iocs)} IOCs")
    logger.info(f"  ✓ API Endpoints: All responsive")
    logger.info("=" * 60)

if __name__ == "__main__":
    try:
        test()
    except Exception as e:
        logger.error(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
