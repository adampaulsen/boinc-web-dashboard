"""General helper utilities"""
import os
import xml.etree.ElementTree as ET
import logging
from .paths import PRICE_FILE, APP_CONFIG_FILE

logger = logging.getLogger(__name__)

def get_kwh_price():
    """Get kWh price from file or return default"""
    if os.path.exists(PRICE_FILE):
        try:
            with open(PRICE_FILE, "r") as f:
                return float(f.read().strip())
        except (ValueError, IOError) as e:
            logger.warning(f"Failed to read KWH price from {PRICE_FILE}: {e}")
    return 0.0828

def get_xml_val(file_path, tag, default="0"):
    """Get value from XML file by tag"""
    if not os.path.exists(file_path):
        return default
    try:
        tree = ET.parse(file_path)
        for elem in tree.getroot().iter(tag):
            return elem.text
    except ET.ParseError as e:
        logger.warning(f"Failed to parse XML file {file_path} for tag {tag}: {e}")
    except Exception as e:
        logger.warning(f"Error reading XML value from {file_path}: {e}")
    return default

def update_xml_file(file_path, root_tag, container_tag, updates):
    """Update XML file with new values"""
    root = ET.Element(root_tag)
    container = ET.SubElement(root, container_tag) if container_tag else root
    for tag, val in updates.items():
        child = ET.SubElement(container, tag)
        child.text = str(val)
    with open(file_path, "w") as f:
        f.write('<?xml version="1.0" encoding="ISO-8859-1" ?>\n' + ET.tostring(root, encoding='unicode'))

def format_time(seconds_str):
    """Convert seconds (as string or float) to human-readable format"""
    try:
        seconds = float(seconds_str)
        if seconds < 0:
            return "N/A"
        
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if secs > 0 or not parts:
            parts.append(f"{secs}s")
        
        return " ".join(parts)
    except (ValueError, TypeError):
        return str(seconds_str)

def read_app_config():
    """Read app_config.xml and return dictionary of app -> cpu_usage"""
    config = {}
    if os.path.exists(APP_CONFIG_FILE):
        try:
            tree = ET.parse(APP_CONFIG_FILE)
            root = tree.getroot()
            for app in root.findall('app'):
                app_name = app.find('name')
                if app_name is not None:
                    cpu_usage = app.find('cpu_usage')
                    if cpu_usage is not None:
                        config[app_name.text] = cpu_usage.text
                    else:
                        config[app_name.text] = "1"
        except Exception as e:
            logger.warning(f"Error reading app_config.xml: {e}")
    return config

def write_app_config(app_configs):
    """Write app_config.xml with given app -> cpu_usage mappings"""
    root = ET.Element('app_config')
    for app_name, cpu_usage in app_configs.items():
        if app_name and cpu_usage:
            app = ET.SubElement(root, 'app')
            name_elem = ET.SubElement(app, 'name')
            name_elem.text = app_name
            cpu_elem = ET.SubElement(app, 'cpu_usage')
            cpu_elem.text = str(int(float(cpu_usage)))
            max_concurrent = ET.SubElement(app, 'max_concurrent')
            max_concurrent.text = "1"
    
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    with open(APP_CONFIG_FILE, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    
    try:
        import pwd
        boinc_user = pwd.getpwnam('boinc')
        os.chmod(APP_CONFIG_FILE, 0o644)
        os.chown(APP_CONFIG_FILE, boinc_user.pw_uid, boinc_user.pw_gid)
    except (KeyError, PermissionError):
        os.chmod(APP_CONFIG_FILE, 0o644)
        logger.warning("Could not set boinc user ownership on app_config.xml")
