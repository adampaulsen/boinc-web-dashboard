"""Input validation utilities"""
import re
from urllib.parse import urlparse

def validate_url(url):
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def validate_file_path(path):
    """Validate file path (prevent directory traversal)"""
    if '..' in path or path.startswith('/'):
        return False
    if not re.match(r'^[a-zA-Z0-9_\-./]+$', path):
        return False
    return True

def validate_numeric_range(value, min_val, max_val):
    """Validate numeric value is in range"""
    try:
        num = float(value)
        return min_val <= num <= max_val
    except (ValueError, TypeError):
        return False

def sanitize_string(value, max_length=1000):
    """Sanitize string input"""
    if not isinstance(value, str):
        return ""
    value = value.replace('\x00', '')
    if len(value) > max_length:
        value = value[:max_length]
    return value
