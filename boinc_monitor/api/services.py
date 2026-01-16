"""Service management API"""
from flask import jsonify, request
import subprocess
import logging

logger = logging.getLogger(__name__)

def get_services_status():
    """Get status of all BOINC-related services"""
    services = ['boinc-client', 'boinc-web', 'boinc-logger', 'boinc-alerts']
    status = {}
    for service in services:
        try:
            result = subprocess.run(
                ["systemctl", "is-active", f"{service}.service"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False
            )
            is_active = result.returncode == 0 and result.stdout.strip() == "active"
            
            result2 = subprocess.run(
                ["systemctl", "is-enabled", f"{service}.service"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False
            )
            is_enabled = result2.returncode == 0 and result2.stdout.strip() == "enabled"
            
            status[service] = {
                "active": is_active,
                "enabled": is_enabled,
                "state": result.stdout.strip() if result.returncode == 0 else "inactive"
            }
        except Exception as e:
            logger.debug(f"Error checking status for {service}: {e}")
            status[service] = {"active": False, "enabled": False, "state": "unknown", "error": str(e)}
    
    return jsonify(status)

def service_control(service_name, action):
    """Control a service: start, stop, restart"""
    allowed_services = ['boinc-client', 'boinc-web', 'boinc-logger', 'boinc-alerts']
    allowed_actions = ['start', 'stop', 'restart']
    
    if service_name not in allowed_services:
        return jsonify({"error": f"Service {service_name} not allowed"}), 400
    
    if action not in allowed_actions:
        return jsonify({"error": f"Action {action} not allowed"}), 400
    
    try:
        result = subprocess.run(
            ["systemctl", action, f"{service_name}.service"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )
        
        if result.returncode == 0:
            logger.info(f"Successfully {action}ed {service_name}.service")
            return jsonify({
                "status": "Success",
                "message": f"{service_name}.service {action}ed successfully"
            })
        else:
            logger.warning(f"Failed to {action} {service_name}.service: {result.stderr}")
            return jsonify({
                "error": f"Failed to {action} {service_name}.service",
                "details": result.stderr
            }), 400
    except subprocess.TimeoutExpired:
        logger.error(f"Timeout {action}ing {service_name}.service")
        return jsonify({"error": f"Timeout {action}ing {service_name}.service"}), 500
    except Exception as e:
        logger.exception(f"Error {action}ing {service_name}.service: {e}")
        return jsonify({"error": f"Error {action}ing {service_name}.service: {str(e)}"}), 500

def get_service_logs(service_name):
    """Get logs for a specific service"""
    allowed_services = ['boinc-client', 'boinc-web', 'boinc-logger', 'boinc-alerts']
    
    if service_name not in allowed_services:
        return jsonify({"error": f"Service {service_name} not allowed"}), 400
    
    try:
        lines = request.args.get('lines', '100', type=int)
        lines = min(lines, 1000)
        
        result = subprocess.run(
            ["journalctl", "-u", f"{service_name}.service", "-n", str(lines), "--no-hostname", "--no-pager"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )
        
        if result.returncode == 0:
            return jsonify({"logs": result.stdout, "service": service_name})
        else:
            return jsonify({"error": "Failed to retrieve logs", "details": result.stderr}), 500
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Timeout retrieving logs"}), 500
    except Exception as e:
        logger.exception(f"Error retrieving logs for {service_name}: {e}")
        return jsonify({"error": f"Error retrieving logs: {str(e)}"}), 500
