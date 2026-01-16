"""BOINC command wrapper utilities with caching"""
import subprocess
import os
import logging
from functools import wraps
from .paths import AUTH_FILE

logger = logging.getLogger(__name__)

def run_boinc_cmd(args):
    """Run a BOINC command and return output"""
    pw = ""
    if os.path.exists(AUTH_FILE):
        with open(AUTH_FILE, 'r') as f:
            pw = f.read().strip()
    cmd = ["boinccmd"]
    if pw:
        cmd += ["--passwd", pw]
    result = subprocess.run(cmd + args, capture_output=True, text=True)
    if result.returncode != 0:
        logger.warning(f"BOINC command failed: {' '.join(cmd + args)} - {result.stderr}")
    return result.stdout

def cached_boinc_cmd(cache, ttl=10):
    """Decorator to cache BOINC command results"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"boinc_{func.__name__}_{str(args)}_{str(kwargs)}"
            cached = cache.get(cache_key)
            if cached is not None:
                return cached
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout=ttl)
            return result
        return wrapper
    return decorator

def get_applications():
    """Get list of applications from running tasks"""
    import re
    apps = set()
    try:
        raw_tasks = run_boinc_cmd(["--get_tasks"])
        for block in raw_tasks.split("-----------"):
            if "active_task_state: EXECUTING" in block:
                exec_match = re.search(r"einstein_([A-Z0-9_]+)_x86_64", block)
                if exec_match:
                    app_base = exec_match.group(1)
                    app_name = f"einstein_{app_base}_x86_64-pc-linux-gnu"
                    apps.add(app_name)
                else:
                    project_match = re.search(r"projects/([^/]+)/([^/\s]+)", block)
                    if project_match:
                        app_name = project_match.group(2)
                        if app_name and app_name not in ['', '.', '..']:
                            apps.add(app_name)
    except Exception as e:
        logger.warning(f"Error getting applications: {e}")
    return sorted(list(apps))
