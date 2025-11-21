import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from backend.onprem.database import create_db_and_tables
from backend.onprem.api import router
from backend.onprem.syslog_collector import SyslogCollector
from backend.onprem.tunnel import tunnel_manager
from backend.onprem.cloud_poller import CloudPoller

collector = None
poller = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global collector, poller

    # Check if running in main process (for reloaders)
    is_main_process = os.getenv("RUN_MAIN") == "true" or True # Simplified for now

    # DB setup
    create_db_and_tables()

    # Start components
    if is_main_process:
        # Start Syslog Collector
        try:
            if collector is None:
                collector = SyslogCollector()
                collector.daemon = True
                collector.start()
                print("Syslog Collector started.")
        except Exception as e:
            print(f"Warning: Could not start Syslog Collector: {e}")
            collector = None
        
        # Start Cloud Poller
        try:
            if poller is None:
                # Ensure downloads dir exists
                download_dir = os.path.join(os.getcwd(), "downloads")
                if not os.path.exists(download_dir):
                    os.makedirs(download_dir)
                    
                poller = CloudPoller(download_dir=download_dir)
                poller.daemon = True
                poller.start()
                print("Cloud Poller started.")
        except Exception as e:
            print(f"Warning: Could not start Cloud Poller: {e}")
            poller = None
        
        # Start SSH Tunnel
        try:
            tunnel_manager.start()
        except Exception as e:
            print(f"Warning: Could not start SSH Tunnel: {e}")

    yield

    # Shutdown
    if is_main_process:
        if collector:
            collector.stop()
            print("Syslog Collector stopped.")
        
        if poller:
            poller.stop()
            print("Cloud Poller stopped.")
        
        tunnel_manager.stop()

# FastAPI app
app = FastAPI(title="Cyber Threat Intelligence - On-Prem", lifespan=lifespan)
app.include_router(router)

# Mount downloads directory for EDL access
# Access via http://localhost:9000/txt/iplist.txt
download_path = os.path.join(os.getcwd(), "downloads")
if not os.path.exists(download_path):
    os.makedirs(download_path)
app.mount("/txt", StaticFiles(directory=download_path), name="txt")

@app.get("/")
def read_root():
    return {"message": "On-Prem Service is running"}
