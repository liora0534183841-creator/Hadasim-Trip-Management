import re
import math

# Validation Constants
ID_LENGTH = 9
MIN_NAME_LENGTH = 2
NAME_PATTERN = r"^[a-zA-Zא-ת\s]+$"

# Boundary Constants for Israel (Used for basic GPS sanity check)
ISRAEL_LAT_MIN, ISRAEL_LAT_MAX = 29.0, 33.5
ISRAEL_LON_MIN, ISRAEL_LON_MAX = 34.0, 36.0

# Mathematical Constants
MINUTES_PER_DEGREE = 60
SECONDS_PER_DEGREE = 3600
EARTH_RADIUS_KM = 6371.0

def validate_id(person_id):
    """Standard Israeli ID validation using Luhn checksum."""
    person_id = str(person_id).zfill(ID_LENGTH)
    
    if not person_id.isdigit() or len(person_id) != ID_LENGTH:
        return False
    
    total_sum = 0
    for i, digit in enumerate(person_id):
        step = int(digit) * ((i % 2) + 1)
        if step > 9:
            step -= 9
        total_sum += step
        
    return total_sum % 10 == 0

def validate_name(name):
    """Basic sanity check for name length and character set."""
    if not name or len(name) < MIN_NAME_LENGTH:
        return False
    return bool(re.match(NAME_PATTERN, name))

def validate_coordinates(lat, lon):
    """Verify if coordinates fall within Israel's geographic boundaries."""
    if lat is None or lon is None:
        return True
    
    return (ISRAEL_LAT_MIN <= lat <= ISRAEL_LAT_MAX and 
            ISRAEL_LON_MIN <= lon <= ISRAEL_LON_MAX)

def dms_to_decimal(degrees, minutes, seconds):
    """Convert DMS coordinates to decimal for mapping engine compatibility."""
    try:
        deg, mins, sec = float(degrees), float(minutes), float(seconds)
        return deg + (mins / MINUTES_PER_DEGREE) + (sec / SECONDS_PER_DEGREE)
    except (ValueError, TypeError):
        return None
    
def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km using the Haversine formula."""
    if None in [lat1, lon1, lat2, lon2]: 
        return None
    
    # Radian conversion
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    
    # Core Haversine calculation
    a = math.sin(dphi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return EARTH_RADIUS_KM * c