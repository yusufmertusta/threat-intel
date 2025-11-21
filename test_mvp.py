import socket
import requests
import time
import sys

def send_syslog(message, port=5514):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(message.encode(), ("127.0.0.1", port))
    print(f"Sent UDP message: {message}")

def test_integration():
    print("Starting Integration Test...")
    
    # 1. Send Syslog
    cef_message = "CEF:0|Security|Firewall|1.0|100|Malicious Traffic|8|src=192.168.1.50 dst=10.0.0.1 dhost=evil.com"
    send_syslog(cef_message)
    
    # Wait for processing
    time.sleep(2)
    
    # 2. Verify Log in On-Prem API
    try:
        resp = requests.get("http://127.0.0.1:8000/dashboard/stats")
        data = resp.json()
        print(f"Dashboard Stats: {data}")
        if data['total_logs'] > 0:
            print("SUCCESS: Log received and saved.")
        else:
            print("FAILURE: Log not found in DB.")
            sys.exit(1)
    except Exception as e:
        print(f"FAILURE: Could not connect to On-Prem API: {e}")
        sys.exit(1)

    # 3. Add Custom List Item
    item = {
        "customer_id": "TEST_CUST",
        "list_type": "blacklist",
        "ioc_value": "1.2.3.4",
        "description": "Test Blacklist IP",
        "shared_with_cloud": True
    }
    try:
        resp = requests.post("http://127.0.0.1:8000/lists/custom", json=item)
        if resp.status_code == 200:
            print("SUCCESS: Custom list item added.")
        else:
            print(f"FAILURE: Failed to add item: {resp.text}")
    except Exception as e:
        print(f"FAILURE: API Error: {e}")

    # 4. Check EDL
    try:
        resp = requests.get("http://127.0.0.1:8000/edl/blacklist.txt")
        content = resp.text
        if "1.2.3.4" in content:
            print("SUCCESS: EDL contains the added IP.")
        else:
            print(f"FAILURE: EDL missing IP. Content: {content}")
    except Exception as e:
        print(f"FAILURE: EDL Error: {e}")

    print("Integration Test Completed.")

if __name__ == "__main__":
    test_integration()
