from fastapi import FastAPI
from contextlib import asynccontextmanager
from backend.cloud.database import create_db_and_tables
from backend.cloud.api import router
from backend.cloud.worker import OSINTWorker

worker = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global worker
    create_db_and_tables()
    
    # Start OSINT Worker
    worker = OSINTWorker(interval_seconds=3600) # Run every hour
    worker.daemon = True
    worker.start()
    print("OSINT Worker started.")
    
    yield
    
    if worker:
        worker.stop()
        print("OSINT Worker stopped.")

app = FastAPI(title="Cyber Threat Intelligence - Cloud", lifespan=lifespan)

app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Cloud Service is running"}
