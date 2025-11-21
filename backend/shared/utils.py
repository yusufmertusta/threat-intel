import re
from datetime import datetime
from typing import Dict, Any

def parse_cef(message: str) -> Dict[str, Any]:
    """
    Parses a CEF formatted syslog message into a dictionary.
    This is a simplified parser for the MVP.
    Example CEF: CEF:0|Vendor|Product|Version|ID|Name|Sev|Extension
    """
    # Basic CEF header parsing
    # CEF:Version|Device Vendor|Device Product|Device Version|Device Event Class ID|Name|Severity|Extension
    
    # Split by pipe, but be careful about escaped pipes (not handling escaped pipes for MVP simplicity)
    parts = message.split('|')
    
    if len(parts) < 7:
        return {} # Invalid CEF

    header = {
        "version": parts[0],
        "device_vendor": parts[1],
        "device_product": parts[2],
        "device_version": parts[3],
        "device_event_class_id": parts[4],
        "name": parts[5],
        "severity": parts[6]
    }
    
    # Parse Extension (Key=Value pairs)
    extension_str = "|".join(parts[7:])
    extensions = {}
    
    # Regex to match key=value pairs, handling spaces in values
    # This is a naive regex, production would need a robust parser
    pattern = re.compile(r'(\w+)=([^=]+)(?:\s|$)')
    
    # A better approach for MVP: Split by space and try to reconstruct k=v
    # But CEF extensions can have spaces in values. 
    # Let's use a simple split and look for =
    
    # For MVP, let's assume standard key=value format
    # We will look for known keys we care about
    known_keys = ["src", "dst", "spt", "dpt", "shost", "dhost", "cs1", "cs2", "msg"]
    
    # Simple string find for MVP
    tokens = extension_str.split(' ')
    current_key = None
    current_value = []
    
    for token in tokens:
        if '=' in token:
            if current_key:
                extensions[current_key] = " ".join(current_value)
            
            k, v = token.split('=', 1)
            current_key = k
            current_value = [v]
        else:
            if current_key:
                current_value.append(token)
                
    if current_key:
        extensions[current_key] = " ".join(current_value)

    return {**header, **extensions}

import ipaddress

def is_internal_ip(ip: str) -> bool:
    """
    Checks if an IP address is internal (private).
    """
    try:
        ip_obj = ipaddress.ip_address(ip)
        return ip_obj.is_private
    except ValueError:
        return False

def normalize_threat_name(threat_name: str) -> str:
    """
    Requirement: "Threth ID /name alanında 2 noktadan sonraki yer alan domain adı alınır 
    parantez içindeki id silinir, zararlı domain alanına yazılır"
    
    Example: "Suspicious DNS Query: google.com (12345)" -> "google.com"
    Example: "Spyware: malicious.net" -> "malicious.net"
    """
    if not threat_name:
        return ""
        
    # Remove content in parenthesis (e.g., the ID)
    name_clean = re.sub(r'\s*\([^)]*\)', '', threat_name)
    
    # Split by colon
    if ':' in name_clean:
        parts = name_clean.split(':')
        # Requirement says "2 noktadan sonraki yer" (after the colon)
        # We take the last part if there are multiple, or just the second part
        # "Suspicious DNS Query: google.com" -> ["Suspicious DNS Query", " google.com"]
        candidate = parts[-1].strip()
        return candidate
            
    return name_clean.strip()
