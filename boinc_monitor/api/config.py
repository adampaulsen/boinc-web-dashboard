"""Configuration management API"""
from flask import jsonify
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
import logging
from ..utils.paths import PREFS_FILE, CONFIG_FILE, APP_CONFIG_FILE

logger = logging.getLogger(__name__)

def view_config(config_type):
    """View BOINC configuration file contents"""
    try:
        config_files = {
            'global_prefs': PREFS_FILE,
            'cc_config': CONFIG_FILE,
            'app_config': APP_CONFIG_FILE
        }
        
        if config_type not in config_files:
            return jsonify({"error": "Invalid config type"}), 400
        
        file_path = config_files[config_type]
        
        if not os.path.exists(file_path):
            return jsonify({"error": f"File not found: {file_path}", "content": ""})
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            xml_str = ET.tostring(root, encoding='unicode')
            dom = minidom.parseString(xml_str)
            content = dom.toprettyxml(indent="  ")
            
            lines = content.split('\n')
            if lines and lines[0].strip().startswith('<?xml'):
                lines = lines[1:]
            while lines and not lines[0].strip():
                lines = lines[1:]
            while lines and not lines[-1].strip():
                lines = lines[:-1]
            content = '\n'.join(lines)
            
        except ET.ParseError as e:
            logger.warning(f"XML parsing failed for {file_path}, returning raw content: {e}")
            with open(file_path, 'r') as f:
                content = f.read()
        except Exception as e:
            logger.warning(f"Error pretty-printing XML for {file_path}, returning raw content: {e}")
            with open(file_path, 'r') as f:
                content = f.read()
        
        return jsonify({"content": content, "file": os.path.basename(file_path)})
    except Exception as e:
        logger.exception(f"Error reading config file {config_type}: {e}")
        return jsonify({"error": str(e), "content": ""}), 500
