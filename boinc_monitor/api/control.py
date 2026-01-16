"""BOINC control API endpoints"""
from flask import jsonify, request
import subprocess
import os
import shutil
import logging
from ..utils.boinc import run_boinc_cmd
from ..utils.validation import validate_url
from ..utils.paths import AUTH_FILE

logger = logging.getLogger(__name__)

def control():
    """Handle BOINC control operations"""
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    d = request.json
    action = d.get('action', '').strip().lower()
    url = d.get('url', '').strip()
    
    ALLOWED_ACTIONS = {'update', 'suspend', 'resume', 'detach', 'attach', 'cleanup',
                       'nomorework', 'allowmorework', 'reset'}
    
    if action not in ALLOWED_ACTIONS:
        return jsonify({"error": f"Invalid action: {action}"}), 400
    
    try:
        if action == "cleanup":
            notices_path = "/var/lib/boinc/notices"
            if os.path.exists(notices_path):
                shutil.rmtree(notices_path)
            os.makedirs(notices_path, exist_ok=True)
            return jsonify({"status": "Cleaned up"})
        elif action == "attach":
            account_key = d.get('key', '').strip()
            if not validate_url(url):
                return jsonify({"error": "Invalid project URL"}), 400
            if not account_key:
                return jsonify({"error": "Account key is required"}), 400
            if len(account_key) < 10:
                return jsonify({"error": "Account key appears to be too short"}), 400
            
            pw = ""
            if os.path.exists(AUTH_FILE):
                with open(AUTH_FILE, 'r') as f:
                    pw = f.read().strip()
            cmd = ["boinccmd"]
            if pw:
                cmd += ["--passwd", pw]
            result = subprocess.run(cmd + ["--project_attach", url, account_key], 
                                   capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                error_msg = result.stderr.strip() if result.stderr else "Unknown error"
                logger.warning(f"BOINC attach failed: {error_msg}")
                if "already attached" in error_msg.lower():
                    return jsonify({"error": "This project is already attached"}), 400
                elif "invalid" in error_msg.lower():
                    return jsonify({"error": "Invalid project URL or account key"}), 400
                else:
                    return jsonify({"error": f"Failed to attach project: {error_msg}"}), 500
            
            output = result.stdout.strip().lower()
            if "error" in output or "failed" in output:
                return jsonify({"error": f"Project attachment failed: {result.stdout.strip()}"}), 400
            
            logger.info(f"Successfully attached project: {url}")
            return jsonify({"status": "Project attachment initiated successfully"})
        else:
            if not validate_url(url):
                return jsonify({"error": "Invalid project URL"}), 400
            run_boinc_cmd(["--project", url, action])
        return jsonify({"status": "Sent"})
    except Exception as e:
        logger.exception(f"Error in control action {action}: {e}")
        return jsonify({"error": "Operation failed"}), 500
