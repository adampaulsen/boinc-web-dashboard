"""Configuration loading and validation"""
import os
import sys
import logging

logger = logging.getLogger(__name__)

# Config file location - can be overridden via environment variable
MONITOR_CONFIG = os.environ.get('BOINC_MONITOR_CONFIG', '/etc/boinc-monitor.conf')

def load_config():
    """Load configuration from config file"""
    config = {}
    if os.path.exists(MONITOR_CONFIG):
        try:
            with open(MONITOR_CONFIG, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        config[key.strip()] = value.strip()
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise
    return config

def validate_config(config):
    """Validate configuration values and show helpful errors"""
    errors = []
    warnings = []
    
    if not config.get('ADMIN_USER'):
        errors.append("ADMIN_USER is required in config file")
    elif len(config.get('ADMIN_USER', '')) < 3:
        warnings.append("ADMIN_USER is very short (minimum 3 characters recommended)")
    
    if not config.get('ADMIN_PASS') or config.get('ADMIN_PASS') == 'CHANGE_ME':
        errors.append("ADMIN_PASS must be set to a secure value (not 'CHANGE_ME')")
    elif len(config.get('ADMIN_PASS', '')) < 8:
        warnings.append("ADMIN_PASS is short (minimum 8 characters recommended)")
    
    if config.get('DISCORD_WEBHOOK'):
        webhook = config.get('DISCORD_WEBHOOK', '')
        if not webhook.startswith('https://discord.com/api/webhooks/'):
            warnings.append("DISCORD_WEBHOOK format may be invalid")
    
    try:
        if config.get('GPU_TEMP_THRESHOLD'):
            val = float(config.get('GPU_TEMP_THRESHOLD'))
            if val < 0 or val > 150:
                errors.append(f"GPU_TEMP_THRESHOLD must be between 0 and 150 (got {val})")
    except ValueError as e:
        errors.append(f"GPU_TEMP_THRESHOLD must be a number: {e}")
    
    try:
        if config.get('CPU_TEMP_THRESHOLD'):
            val = float(config.get('CPU_TEMP_THRESHOLD'))
            if val < 0 or val > 150:
                errors.append(f"CPU_TEMP_THRESHOLD must be between 0 and 150 (got {val})")
    except ValueError as e:
        errors.append(f"CPU_TEMP_THRESHOLD must be a number: {e}")
    
    try:
        if config.get('KWH_PRICE'):
            val = float(config.get('KWH_PRICE'))
            if val < 0 or val > 10:
                errors.append(f"KWH_PRICE must be between 0 and 10 (got {val})")
    except ValueError as e:
        errors.append(f"KWH_PRICE must be a number: {e}")
    
    if errors:
        error_msg = "Configuration errors:
  " + "
  ".join(errors)
        if warnings:
            error_msg += "

Warnings:
  " + "
  ".join(warnings)
        return False, error_msg
    elif warnings:
        warning_msg = "Configuration warnings:
  " + "
  ".join(warnings)
        return True, warning_msg
    
    return True, None

def get_config():
    """Get validated configuration, exit if invalid"""
    config = load_config()
    is_valid, validation_msg = validate_config(config)
    
    if not is_valid:
        logger.error(f"
{validation_msg}
")
        print(f"
ERROR: Configuration validation failed!
{validation_msg}
", file=sys.stderr)
        print("Please fix the configuration file and restart the service.", file=sys.stderr)
        sys.exit(1)
    elif validation_msg:
        logger.warning(f"
{validation_msg}
")
    
    return config
