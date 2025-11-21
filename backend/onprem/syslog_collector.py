import socket
import threading
import logging
from sqlmodel import Session
from backend.onprem.database import engine
from backend.shared.models import ThreatLog, Severity, LogType, SourceFlag
from backend.shared.utils import parse_cef, normalize_threat_name, is_internal_ip
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

UDP_IP = "0.0.0.0"
UDP_PORT = 5514 # Using 5514 to avoid permission issues on some OS, can be 514

class SyslogCollector(threading.Thread):
    def __init__(self, port=UDP_PORT):
        super().__init__()
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((UDP_IP, self.port))
        self.running = True

    def run(self):
        logger.info(f"Syslog Collector started on port {self.port}")
        while self.running:
            try:
                data, addr = self.sock.recvfrom(4096) # Buffer size
                message = data.decode('utf-8').strip()
                self.process_log(message, addr[0])
            except Exception as e:
            except Exception as e:
                logger.error(f"Error receiving syslog: {e}")

    def determine_log_type(self, parsed: dict) -> LogType:
        dpt = parsed.get('dpt')
        if not dpt:
            return LogType.FIREWALL # Default to Firewall if no port
            
        try:
            port = int(dpt)
            if port in [80, 443, 8080, 8443]:
                return LogType.WEB
            elif port == 53:
                return LogType.DNS
        except:
            pass
            
        return LogType.FIREWALL

    def process_log(self, message: str, source_ip: str):
        """
        Parses and saves the log to DB.
        """
        parsed = parse_cef(message)
        if not parsed:
            logger.warning(f"Failed to parse CEF: {message}")
            return

        # Extract fields based on requirements
        # Map CEF severity to Enum
        cef_sev = parsed.get('severity', '0')
        severity = Severity.INFO
        try:
            sev_int = int(cef_sev)
            if sev_int >= 8: severity = Severity.CRITICAL
            elif sev_int >= 6: severity = Severity.HIGH
            elif sev_int >= 4: severity = Severity.MEDIUM
            else: severity = Severity.LOW
        except:
            pass

        # Normalize Threat Name
        raw_threat_name = parsed.get('name', 'Unknown')
        threat_name = normalize_threat_name(raw_threat_name)
        
        # Extract Malicious Domain/Hash from extensions if available
        # In real CEF, these are often in 'cs1', 'cs2' or specific fields.
        # For MVP, we assume they might be in the message or extensions.
        # Let's check common keys:
        malicious_domain = parsed.get('dhost') or parsed.get('dst') # Simplified
        
        # Requirement: "Source ip eğer internal ip bloklarında ise (10.0.0.0/8 gibi) bu saldırgan olarak kabul edilmez ve zararlı ip listesine eklenmez"
        log_source_ip = parsed.get('src', source_ip)
        if is_internal_ip(log_source_ip):
            logger.info(f"Ignored internal IP: {log_source_ip}")
            return

        with Session(engine) as session:
            # Check for duplicate (same IP, same Threat Name) to increment count
            # Requirement: "Aynı ip den gelen aynı Threat ID/Name olan kayıtlarda sadece db deki count değeri artmalı"
            existing_log = session.query(ThreatLog).filter(
                ThreatLog.source_ip == log_source_ip,
                ThreatLog.threat_id_name == threat_name
            ).first()

            if existing_log:
                existing_log.count += 1
                # existing_log.last_seen = datetime.utcnow() # We should add last_seen to model if needed, but using log_datetime for now
                session.add(existing_log)
            else:
                new_log = ThreatLog(
                    customer_id="DEFAULT_CUST", # Placeholder
                    device_id=parsed.get('device_product', 'Unknown'),
                    log_datetime=datetime.utcnow(),
                    source_ip=log_source_ip,
                    source_country="Unknown", # Need GeoIP lib for this, skipping for MVP
                    severity=severity,
                    type=self.determine_log_type(parsed),
                    threat_id_name=threat_name,
                    malicious_domain=malicious_domain,
                    count=1,
                    source_flag=SourceFlag.AUTO
                )
                session.add(new_log)
            
            session.commit()
            logger.info(f"Log processed: {threat_name} from {log_source_ip}")

    def stop(self):
        self.running = False
        self.sock.close()
