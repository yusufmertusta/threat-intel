from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field
from enum import Enum

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class LogType(str, Enum):
    VULNERABILITY = "Vulnerability"
    SPYWARE = "Spyware"
    TRAFFIC = "Traffic"
    OTHER = "Other"

class SourceFlag(str, Enum):
    AUTO = "A" # From devices
    MANUAL = "M" # From manual blacklist

class ThreatLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: str
    device_id: str
    log_datetime: datetime
    source_ip: str
    source_country: Optional[str] = None
    severity: Severity
    type: LogType
    threat_id_name: Optional[str] = None
    malicious_domain: Optional[str] = None
    malicious_hash: Optional[str] = None
    count: int = 1
    source_flag: SourceFlag = SourceFlag.AUTO

class ListType(str, Enum):
    BLACKLIST = "blacklist"
    WHITELIST = "whitelist"

class CustomList(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: str
    list_type: ListType
    ioc_value: str # IP or Domain
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    shared_with_cloud: bool = False

class IOCType(str, Enum):
    IP = "ip"
    DOMAIN = "domain"
    HASH = "hash"

class AggregatedIOC(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ioc_value: str
    ioc_type: IOCType
    first_seen: datetime
    last_seen: datetime
    reputation_score: int = 0
    sources: str # JSON string of sources

class Settings(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: str = "CUST-001"
    smtp_server: Optional[str] = None
    smtp_port: Optional[str] = "587"
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    alert_email: Optional[str] = None
    # EDL Source selections (stored as JSON or individual bools - using bools for simplicity)
    edl_iplist: bool = True
    edl_domainlist: bool = True
    edl_usomip: bool = True
    edl_custom_blacklist: bool = True
    edl_custom_whitelist: bool = False
    
    # SSH Tunnel Settings
    ssh_host: str = "172.16.102.24"
    ssh_port: int = 22
    ssh_username: str = "s3e"
    ssh_password: Optional[str] = "Qaz12345"
    ssh_key_path: Optional[str] = None
    cloud_api_port: int = 9001 # Port of the Cloud API on the remote server

class FalsePositiveStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class FalsePositiveReport(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ioc_value: str
    customer_id: str
    reason: str
    reported_at: datetime = Field(default_factory=datetime.utcnow)
    status: FalsePositiveStatus = FalsePositiveStatus.PENDING
    admin_notes: Optional[str] = None

class SourceType(str, Enum):
    PAID = "Paid"
    FREE = "Free"

class OSINTSource(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    url: str
    is_paid: bool = False
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    active: bool = True

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str
    role: str = "user" # admin, user, cloud_admin
    is_active: bool = True
    api_url: Optional[str] = None
