"""BOINC file paths - configurable via environment variables"""
import os

# Get base directories from environment or use defaults
BOINC_DATA_DIR = os.environ.get('BOINC_DATA_DIR', '/var/lib/boinc')
BOINC_CONFIG_DIR = os.environ.get('BOINC_CONFIG_DIR', '/etc')

# BOINC file paths
AUTH_FILE = os.path.join(BOINC_DATA_DIR, "gui_rpc_auth.cfg")
CONFIG_FILE = os.path.join(BOINC_DATA_DIR, "cc_config.xml")
PREFS_FILE = os.path.join(BOINC_DATA_DIR, "global_prefs_override.xml")
APP_CONFIG_FILE = os.path.join(BOINC_DATA_DIR, "app_config.xml")
DB_PATH = os.path.join(BOINC_DATA_DIR, "boinc_history.db")
PRICE_FILE = os.path.join(BOINC_DATA_DIR, "pricing.cfg")
GLOBAL_PREFS_OVERRIDE = os.path.join(BOINC_DATA_DIR, "global_prefs_override.xml")
