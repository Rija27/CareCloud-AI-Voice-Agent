import re
from typing import Optional


def normalize_phone_number(phone: str) -> str:
    """
    Normalize phone number to E.164 format.
    
    Accepts various formats:
    - (212) 555-1234
    - 212-555-1234
    - 2125551234
    - +1 212 555 1234
    - +12125551234
    
    Returns normalized format: +12125551234
    """
    if not phone:
        return ""
    
    # Remove all non-digit characters except leading +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Remove leading + if present (will add it back)
    if cleaned.startswith('+'):
        cleaned = cleaned[1:]
    
    # Handle 10-digit numbers (assume US)
    if len(cleaned) == 10:
        cleaned = '1' + cleaned
    
    # Handle 11-digit numbers starting with 1 (US)
    if len(cleaned) == 11 and cleaned.startswith('1'):
        pass  # Already correct
    
    # If it starts with country code but not 1, still try to use it
    # But for US numbers, enforce +1 format
    if not cleaned.startswith('1') and len(cleaned) == 10:
        cleaned = '1' + cleaned
    
    return f"+{cleaned}"


def validate_phone_number(phone: str) -> bool:
    """
    Validate that a phone number is in acceptable format.
    
    Returns True if valid, False otherwise.
    """
    if not phone:
        return False
    
    normalized = normalize_phone_number(phone)
    
    # E.164 format validation: +[country code][phone number]
    # For US: +1XXXXXXXXXX (1 + 10 digits)
    if re.match(r'^\+1\d{10}$', normalized):
        return True
    
    return False


def is_valid_us_state(state: str) -> bool:
    """
    Check if state is a valid 2-letter US state code.
    """
    valid_states = {
        'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
        'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
        'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
        'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
        'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
        'DC', 'AS', 'GU', 'MP', 'PR', 'UM', 'VI'
    }
    return state.upper() in valid_states


def state_full_to_abbrev(state_name: str) -> Optional[str]:
    """
    Convert full state name to 2-letter abbreviation.
    
    Returns the abbreviation if found, None otherwise.
    """
    state_map = {
        'alabama': 'AL', 'alaska': 'AK', 'arizona': 'AZ', 'arkansas': 'AR',
        'california': 'CA', 'colorado': 'CO', 'connecticut': 'CT', 'delaware': 'DE',
        'florida': 'FL', 'georgia': 'GA', 'hawaii': 'HI', 'idaho': 'ID',
        'illinois': 'IL', 'indiana': 'IN', 'iowa': 'IA', 'kansas': 'KS',
        'kentucky': 'KY', 'louisiana': 'LA', 'maine': 'ME', 'maryland': 'MD',
        'massachusetts': 'MA', 'michigan': 'MI', 'minnesota': 'MN', 'mississippi': 'MS',
        'missouri': 'MO', 'montana': 'MT', 'nebraska': 'NE', 'nevada': 'NV',
        'new hampshire': 'NH', 'new jersey': 'NJ', 'new mexico': 'NM', 'new york': 'NY',
        'north carolina': 'NC', 'north dakota': 'ND', 'ohio': 'OH', 'oklahoma': 'OK',
        'oregon': 'OR', 'pennsylvania': 'PA', 'rhode island': 'RI', 'south carolina': 'SC',
        'south dakota': 'SD', 'tennessee': 'TN', 'texas': 'TX', 'utah': 'UT',
        'vermont': 'VT', 'virginia': 'VA', 'washington': 'WA', 'west virginia': 'WV',
        'wisconsin': 'WI', 'wyoming': 'WY', 'district of columbia': 'DC'
    }
    return state_map.get(state_name.lower())


def is_valid_zip_code(zip_code: str) -> bool:
    """
    Validate US ZIP code format (XXXXX or XXXXX-XXXX).
    """
    if not zip_code:
        return False
    
    # Standard 5-digit ZIP
    if re.match(r'^\d{5}$', zip_code):
        return True
    
    # ZIP+4 format
    if re.match(r'^\d{5}-\d{4}$', zip_code):
        return True
    
    return False
