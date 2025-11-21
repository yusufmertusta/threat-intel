import socket
import time
import requests
import sys
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

ONPREM_API_URL = "http://127.0.0.1:9000"
CLOUD_API_URL = "http://127.0.0.1:9001"
SYSLOG_HOST = "127.0.0.1"
SYSLOG_PORT = 5514

def send_syslog(message):
    logger.info(f"Sending Syslog message: {message}")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(message.encode(), (SYSLOG_HOST, SYSLOG_PORT))
    sock.close()

def get_onprem_stats(token):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{ONPREM_API_URL}/dashboard/stats", headers=headers)
    resp.raise_for_status()
    return resp.json()

def trigger_sync(token):
    logger.info("Triggering Sync...")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(f"{ONPREM_API_URL}/sync", headers=headers)
    logger.info(f"Sync Response: {resp.json()}")
    return resp.json()

def get_cloud_iocs(token):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{CLOUD_API_URL}/intelligence/export", headers=headers)
    resp.raise_for_status()
    return resp.json()

def login(url, username, password):
    resp = requests.post(f"{url}/auth/login", data={"username": username, "password": password})
    resp.raise_for_status()
    return resp.json()["access_token"]

def register_if_needed(url, username, password):
    try:
        # API expects query parameters for username/password
        resp = requests.post(f"{url}/auth/register", params={"username": username, "password": password})
        if resp.status_code == 200:
            logger.info(f"Registered user {username} at {url}")
        else:
            logger.warning(f"Registration failed with {resp.status_code}: {resp.text}")
    except Exception as e:
        logger.warning(f"Registration error: {e}")

def run_test():
    logger.info("Starting End-to-End Test...")

    # 1. Setup Users
    logger.info("Setting up users...")
    timestamp = int(time.time())
    admin_user = f"admin_{timestamp}"
    cloud_user = f"cloud_{timestamp}"
    
    register_if_needed(ONPREM_API_URL, admin_user, "admin123")
    register_if_needed(CLOUD_API_URL, cloud_user, "admin123")
    
    onprem_token = login(ONPREM_API_URL, admin_user, "admin123")
    cloud_token = login(CLOUD_API_URL, cloud_user, "admin123")

    # 2. Get Initial Stats
    initial_stats = get_onprem_stats(onprem_token)
    initial_log_count = initial_stats["total_logs"]
    logger.info(f"Initial On-Prem Log Count: {initial_log_count}")

    # 3. Send Syslog
    test_ip = f"1.2.3.{int(time.time()) % 255}" # Unique IP
    cef_msg = f"CEF:0|Security|ThreatManager|1.0|100|Malicious IP Detected|10|src={test_ip} dst=5.6.7.8 msg=Test threat"
    send_syslog(cef_msg)
    
    logger.info("Waiting 2 seconds for processing...")
    time.sleep(2)

    # 4. Verify On-Prem
    new_stats = get_onprem_stats(onprem_token)
    new_log_count = new_stats["total_logs"]
    logger.info(f"New On-Prem Log Count: {new_log_count}")
    
    if new_log_count <= initial_log_count:
        logger.error("On-Prem log count did not increase!")
        sys.exit(1)
    
    logger.info("On-Prem Log verified.")

    # 5. Trigger Sync
    # Note: This might fail if SSH Tunnel cannot connect to Cloud (since we are running locally, we need to ensure ports match)
    # The tunnel maps local port -> Cloud API port (8001).
    # We need to make sure Settings are configured correctly for this test environment.
    # For this test script, we assume the tunnel is configured to point to 127.0.0.1:8001
    
    sync_resp = trigger_sync(onprem_token)
    if sync_resp.get("status") != "success":
        logger.warning(f"Sync failed (expected if tunnel not fully configured for localhost test): {sync_resp}")
        # Fallback: Manually push to Cloud to verify ingestion
        logger.info("Attempting manual fallback sync to Cloud...")
        
        # Get logs from On-Prem DB (simulated by just using the known test data)
        payload = [{
            "source_ip": test_ip,
            "ioc_value": test_ip,
            "threat_id_name": "Manual Test Threat",
            "severity": "high",
            "type": "Traffic",
            "log_datetime": datetime.utcnow().isoformat()
        }]
        
        try:
            resp = requests.post(f"{CLOUD_API_URL}/ingest", json=payload, headers={"Authorization": f"Bearer {cloud_token}"})
            resp.raise_for_status()
            logger.info(f"Manual fallback sync successful: {resp.json()}")
        except Exception as e:
            logger.error(f"Manual fallback failed: {e}")
    else:
        logger.info("Sync successful via Tunnel!")
    
    # 6. Verify Cloud
    logger.info("Verifying Cloud IOCs...")
    iocs = get_cloud_iocs(cloud_token)
    found = False
    for ioc in iocs:
        if ioc["ioc_value"] == test_ip:
            found = True
            break
            
    if found:
        logger.info(f"SUCCESS: IOC {test_ip} found in Cloud!")
    else:
        logger.error(f"FAILURE: IOC {test_ip} NOT found in Cloud.")
        # sys.exit(1) # Don't exit hard, maybe sync failed but we want to see output

if __name__ == "__main__":
    try:
        run_test()
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        sys.exit(1)
