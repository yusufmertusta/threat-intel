import time
import threading
import logging
import requests
import os
from datetime import datetime
from typing import List, Dict

# Configure logging
logger = logging.getLogger(__name__)

class CloudPoller(threading.Thread):
    def __init__(self, cloud_url: str = "http://127.0.0.1:9001", interval_seconds: int = 300, download_dir: str = "downloads"):
        super().__init__()
        self.cloud_url = cloud_url
        self.interval = interval_seconds
        self.download_dir = download_dir
        self.running = True
        
        # Ensure download directory exists
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)

    def run(self):
        logger.info(f"Cloud Poller started. Syncing from {self.cloud_url} every {self.interval}s")
        while self.running:
            try:
                self.sync_intelligence()
            except Exception as e:
                logger.error(f"Error syncing with Cloud: {e}")
            
            # Sleep in chunks
            for _ in range(self.interval):
                if not self.running:
                    break
                time.sleep(1)

    def sync_intelligence(self):
        """
        Fetches IOCs from Cloud and saves them to local files.
        """
        logger.info("Checking for Cloud updates...")
        try:
            # In a real app, we would use a token here
            resp = requests.get(f"{self.cloud_url}/intelligence/export", params={"format": "json"}, timeout=10)
            resp.raise_for_status()
            iocs = resp.json()
            
            if not iocs:
                logger.info("No IOCs returned from Cloud.")
                return

            self.process_iocs(iocs)
            logger.info(f"Successfully synced {len(iocs)} IOCs.")
            
        except requests.exceptions.ConnectionError:
            logger.warning(f"Could not connect to Cloud at {self.cloud_url}. Is it running?")
        except Exception as e:
            logger.error(f"Sync failed: {e}")

    def process_iocs(self, iocs: List[Dict]):
        """
        Separates IOCs by type and writes to files.
        """
        ip_list = []
        domain_list = []
        
        for ioc in iocs:
            val = ioc.get("ioc_value")
            itype = ioc.get("ioc_type", "IP")
            
            if not val:
                continue
                
            if itype == "IP":
                ip_list.append(val)
            elif itype == "Domain":
                domain_list.append(val)
            # Add other types if needed
            
        # Write to files
        self.write_list("iplist.txt", ip_list)
        self.write_list("domainlist.txt", domain_list)
        
        # We could also write a combined JSON
        # with open(os.path.join(self.download_dir, "all_iocs.json"), "w") as f:
        #     json.dump(iocs, f)

    def write_list(self, filename: str, items: List[str]):
        path = os.path.join(self.download_dir, filename)
        try:
            with open(path, "w") as f:
                f.write("\n".join(items))
        except Exception as e:
            logger.error(f"Failed to write {filename}: {e}")

    def stop(self):
        self.running = False
