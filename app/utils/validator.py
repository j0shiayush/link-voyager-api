import re
from typing import Optional

def extract_vanity_name(url_or_identifier: str) -> Optional[str]:
    """
    Extracts the public vanity identifier from any standard LinkedIn profile URL.
    Handles trailing slashes, query parameters, and plain vanity names.
    """
    if not url_or_identifier:
        return None
    
    clean_input = url_or_identifier.strip()
    
    pattern = r"(?:https?:\/\/)?(?:www\.)?linkedin\.com\/in\/([a-zA-Z0-9\-_%]+)"
    match = re.search(pattern, clean_input)
    
    if match:
        return match.group(1).rstrip("/")
    
    if re.match(r"^[a-zA-Z0-9\-_%]+$", clean_input):
        return clean_input
        
    return None