from abc import ABC, abstractmethod
from typing import List, Dict, Any
import requests
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class OSINTClient(ABC):
    @abstractmethod
    def fetch_iocs(self) -> List[Dict[str, Any]]:
        """
        Fetches IOCs from the source.
        Returns a list of dicts with keys: ioc_value, ioc_type, first_seen, last_seen, confidence, raw_data
        """
        pass

class AbuseIPDBClient(OSINTClient):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.abuseipdb.com/api/v2"

    def fetch_iocs(self) -> List[Dict[str, Any]]:
        # Mock implementation for MVP if no key provided, or real if key exists
        if not self.api_key or self.api_key == "mock_key":
            return self._get_mock_data()
            
        headers = {
            'Key': self.api_key,
            'Accept': 'application/json'
        }
        params = {
            'count': 100,
            'confidenceMinimum': 90
        }
        try:
            response = requests.get(f"{self.base_url}/blacklist", headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            iocs = []
            for item in data.get('data', []):
                iocs.append({
                    "ioc_value": item.get('ipAddress'),
                    "ioc_type": "ip",
                    "first_seen": datetime.utcnow(), # AbuseIPDB blacklist doesn't always give first seen in this endpoint
                    "last_seen": datetime.strptime(item.get('lastReportedAt'), "%Y-%m-%dT%H:%M:%S+00:00") if item.get('lastReportedAt') else datetime.utcnow(),
                    "confidence": item.get('confidenceScore', 0),
                    "raw_data": str(item)
                })
            return iocs
        except Exception as e:
            logger.error(f"AbuseIPDB fetch failed: {e}")
            return []

    def _get_mock_data(self):
        return [
            {"ioc_value": "1.2.3.4", "ioc_type": "ip", "first_seen": datetime.utcnow(), "last_seen": datetime.utcnow(), "confidence": 100, "raw_data": "mock"},
            {"ioc_value": "5.6.7.8", "ioc_type": "ip", "first_seen": datetime.utcnow(), "last_seen": datetime.utcnow(), "confidence": 95, "raw_data": "mock"}
        ]

class AlienVaultOTXClient(OSINTClient):
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OTX_API_KEY")
        
    def fetch_iocs(self) -> List[Dict[str, Any]]:
        if not self.api_key:
            return []
            
        iocs = []
        try:
            # Example: Get subscribed pulses (simplified)
            url = "https://otx.alienvault.com/api/v1/pulses/subscribed"
            headers = {"X-OTX-API-KEY": self.api_key}
            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                for pulse in data.get("results", []):
                    for indicator in pulse.get("indicators", []):
                        iocs.append({
                            "ioc_value": indicator["indicator"],
                            "ioc_type": indicator["type"], # Needs mapping
                            "first_seen": datetime.utcnow(), # OTX has created dates, simplified here
                            "last_seen": datetime.utcnow()
                        })
        except Exception as e:
            logging.error(f"OTX Fetch Error: {e}")
            
        return iocs

class ThreatFoxClient(OSINTClient):
    def __init__(self):
        self.url = "https://threatfox-api.abuse.ch/api/v1/"
        
    def fetch_iocs(self) -> List[Dict[str, Any]]:
        payload = {
            "query": "get_iocs",
            "days": 1
        }
        try:
            response = requests.post(self.url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if data.get("query_status") != "ok":
                return []
                
            iocs = []
            for item in data.get("data", []):
                ioc_type = "ip" if item.get("ioc_type") in ["ip:port", "ip"] else "domain" if item.get("ioc_type") == "domain" else "hash"
                if ioc_type == "hash" and item.get("ioc_type") not in ["md5", "sha256"]:
                     continue # Skip complex types for now
                     
                iocs.append({
                    "ioc_value": item.get("ioc"),
                    "ioc_type": ioc_type,
                    "first_seen": datetime.strptime(item.get("first_seen_utc"), "%Y-%m-%d %H:%M:%S") if item.get("first_seen_utc") else datetime.utcnow(),
                    "last_seen": datetime.utcnow(), # ThreatFox gives first seen mostly
                    "confidence": item.get("confidence_level", 50),
                    "raw_data": str(item)
                })
            return iocs
        except Exception as e:
            logger.error(f"ThreatFox fetch failed: {e}")
            return []
