import logging
import threading
import time
from typing import Optional
from sqlmodel import Session, select
from backend.onprem.database import engine
from backend.shared.models import Settings

logger = logging.getLogger(__name__)

try:
    from sshtunnel import SSHTunnelForwarder
except ImportError:
    logger.warning("sshtunnel module not found. SSH Tunneling will be disabled.")
    SSHTunnelForwarder = None

class SSHTunnelManager:
    _instance = None
    _tunnel: Optional['SSHTunnelForwarder'] = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(SSHTunnelManager, cls).__new__(cls)
        return cls._instance

    def start(self):
        if not SSHTunnelForwarder:
            logger.error("Cannot start SSH Tunnel: sshtunnel library is missing.")
            return

        if self._tunnel and self._tunnel.is_active:
            logger.info("SSH Tunnel is already active.")
            return

        with Session(engine) as session:
            settings = session.exec(select(Settings)).first()
            if not settings:
                logger.warning("No settings found. Cannot start SSH Tunnel.")
                return

            if not settings.ssh_host or not settings.ssh_username:
                logger.warning("SSH Host or Username not configured.")
                return

            try:
                logger.info(f"Starting SSH Tunnel to {settings.ssh_host}...")
                
                # Determine auth method
                ssh_pkey = settings.ssh_key_path if settings.ssh_key_path else None
                ssh_password = settings.ssh_password if not ssh_pkey else None

                self._tunnel = SSHTunnelForwarder(
                    (settings.ssh_host, settings.ssh_port),
                    ssh_username=settings.ssh_username,
                    ssh_password=ssh_password,
                    ssh_pkey=ssh_pkey,
                    remote_bind_address=('127.0.0.1', settings.cloud_api_port),
                    local_bind_address=('127.0.0.1', settings.cloud_api_port), # Bind to same port locally for simplicity
                    set_keepalive=30.0
                )
                
                self._tunnel.start()
                logger.info(f"SSH Tunnel established! Local port {self._tunnel.local_bind_port} -> Remote {settings.cloud_api_port}")
                
            except Exception as e:
                logger.error(f"Failed to start SSH Tunnel: {e}")
                self._tunnel = None

    def stop(self):
        if self._tunnel:
            logger.info("Stopping SSH Tunnel...")
            self._tunnel.stop()
            self._tunnel = None
            logger.info("SSH Tunnel stopped.")

    def get_local_bind_port(self):
        if self._tunnel and self._tunnel.is_active:
            return self._tunnel.local_bind_port
        return None

tunnel_manager = SSHTunnelManager()
