"""Alert management API"""
from flask import jsonify, request
import os
import subprocess
import time
import logging
import requests
from ..utils.config import MONITOR_CONFIG
from ..utils.validation import validate_numeric_range

logger = logging.getLogger(__name__)

def save_alert_settings():
    """Save alert configuration settings"""
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    d = request.json
    
    try:
        gpu_temp = float(d.get('gpu_temp_threshold', 75.0))
        if not validate_numeric_range(gpu_temp, 0, 150):
            return jsonify({"error": "GPU temperature threshold must be between 0 and 150"}), 400
        
        cpu_temp = float(d.get('cpu_temp_threshold', 80.0))
        if not validate_numeric_range(cpu_temp, 0, 150):
            return jsonify({"error": "CPU temperature threshold must be between 0 and 150"}), 400
        
        rac_floor = float(d.get('rac_floor', 500.0))
        if not validate_numeric_range(rac_floor, 0, 10000):
            return jsonify({"error": "RAC floor must be between 0 and 10000"}), 400
        
        discord_enabled = bool(d.get('discord_enabled', False))
        discord_webhook = d.get('discord_webhook', '').strip()
        
        if discord_enabled and not discord_webhook:
            return jsonify({"error": "Discord webhook URL is required when Discord alerts are enabled"}), 400
        
        if discord_webhook and not discord_webhook.startswith('https://discord.com/api/webhooks/'):
            return jsonify({"error": "Invalid Discord webhook URL format"}), 400
            
    except (ValueError, TypeError) as e:
        return jsonify({"error": f"Invalid input value: {e}"}), 400
    
    try:
        config_lines = []
        if os.path.exists(MONITOR_CONFIG):
            with open(MONITOR_CONFIG, 'r') as f:
                config_lines = f.readlines()
        
        updated = {}
        new_lines = []
        for line in config_lines:
            line_stripped = line.strip()
            if line_stripped and not line_stripped.startswith('#') and '=' in line:
                key = line_stripped.split('=', 1)[0].strip()
                if key in ['GPU_TEMP_THRESHOLD', 'CPU_TEMP_THRESHOLD', 'RAC_FLOOR', 'DISCORD_WEBHOOK']:
                    updated[key] = True
                    if key == 'GPU_TEMP_THRESHOLD':
                        new_lines.append(f"GPU_TEMP_THRESHOLD={gpu_temp}\n")
                    elif key == 'CPU_TEMP_THRESHOLD':
                        new_lines.append(f"CPU_TEMP_THRESHOLD={cpu_temp}\n")
                    elif key == 'RAC_FLOOR':
                        new_lines.append(f"RAC_FLOOR={rac_floor}\n")
                    elif key == 'DISCORD_WEBHOOK':
                        if discord_enabled:
                            new_lines.append(f"DISCORD_WEBHOOK={discord_webhook}\n")
                else:
                    new_lines.append(line)
            else:
                new_lines.append(line)
        
        if 'GPU_TEMP_THRESHOLD' not in updated:
            new_lines.append(f"GPU_TEMP_THRESHOLD={gpu_temp}\n")
        if 'CPU_TEMP_THRESHOLD' not in updated:
            new_lines.append(f"CPU_TEMP_THRESHOLD={cpu_temp}\n")
        if 'RAC_FLOOR' not in updated:
            new_lines.append(f"RAC_FLOOR={rac_floor}\n")
        if 'DISCORD_WEBHOOK' not in updated and discord_enabled:
            new_lines.append(f"DISCORD_WEBHOOK={discord_webhook}\n")
        
        with open(MONITOR_CONFIG, 'w') as f:
            f.writelines(new_lines)
        
        try:
            result = subprocess.run(
                ["systemctl", "restart", "boinc-alerts.service"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False
            )
            if result.returncode == 0:
                logger.info("boinc-alerts.service restarted successfully after alert settings change")
                return jsonify({
                    "status": "Success",
                    "message": "Alert settings saved and boinc-alerts.service restarted."
                })
            else:
                logger.warning(f"Failed to restart boinc-alerts.service: {result.stderr}")
                return jsonify({
                    "status": "Success",
                    "message": "Alert settings saved, but failed to restart boinc-alerts.service. Please restart manually.",
                    "warning": result.stderr
                })
        except Exception as e:
            logger.warning(f"Error restarting boinc-alerts.service: {e}")
            return jsonify({
                "status": "Success",
                "message": "Alert settings saved, but failed to restart service. Please restart boinc-alerts.service manually."
            })
    except Exception as e:
        logger.exception(f"Error saving alert settings: {e}")
        return jsonify({"error": "Failed to save alert settings"}), 500

def test_discord_webhook():
    """Test Discord webhook URL"""
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    d = request.json
    webhook_url = d.get('webhook_url', '').strip()
    
    if not webhook_url:
        return jsonify({"error": "Webhook URL is required"}), 400
    
    if not webhook_url.startswith('https://discord.com/api/webhooks/'):
        return jsonify({"error": "Invalid Discord webhook URL format"}), 400
    
    try:
        payload = {
            "embeds": [{
                "title": "BOINC Monitor - Webhook Test",
                "description": "✅ This is a test message from your BOINC Monitor dashboard.\n\nIf you can see this message, your Discord webhook is configured correctly!",
                "color": 5814783,
                "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                "footer": {
                    "text": "BOINC Monitor Test"
                }
            }]
        }
        
        response = requests.post(webhook_url, json=payload, timeout=10)
        
        if response.status_code == 204:
            return jsonify({
                "status": "Success",
                "message": "Test message sent successfully to Discord!"
            })
        elif response.status_code == 404:
            return jsonify({
                "error": "Webhook not found. Please check that the webhook URL is correct."
            }), 400
        elif response.status_code == 401:
            return jsonify({
                "error": "Unauthorized. The webhook URL may be invalid or expired."
            }), 400
        else:
            return jsonify({
                "error": f"Discord API returned status {response.status_code}: {response.text}"
            }), 400
            
    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Please check your network connection."}), 400
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Could not connect to Discord. Please check your network connection."}), 400
    except requests.exceptions.RequestException as e:
        logger.exception(f"Error testing Discord webhook: {e}")
        return jsonify({"error": f"Failed to send test message: {str(e)}"}), 500
    except Exception as e:
        logger.exception(f"Unexpected error testing Discord webhook: {e}")
        return jsonify({"error": "An unexpected error occurred while testing the webhook"}), 500

"""Enhanced alert management with rules engine and history"""
from flask import jsonify, request
import logging
from ..utils.database import get_db_connection
from ..utils.paths import DB_PATH

logger = logging.getLogger(__name__)

def evaluate_alert_rule(rule, metrics):
    """Evaluate an alert rule against current metrics"""
    # Simple rule engine: supports AND, OR, comparison operators
    # Example: "rac < 1000 AND gpu_temp > 80"
    try:
        # Parse rule (simplified - full implementation would use a proper parser)
        if 'AND' in rule:
            parts = rule.split('AND')
            return all(evaluate_condition(p.strip(), metrics) for p in parts)
        elif 'OR' in rule:
            parts = rule.split('OR')
            return any(evaluate_condition(p.strip(), metrics) for p in parts)
        else:
            return evaluate_condition(rule.strip(), metrics)
    except Exception as e:
        logger.error(f"Error evaluating rule: {e}")
        return False

def evaluate_condition(condition, metrics):
    """Evaluate a single condition"""
    # Parse: "metric operator value"
    # Example: "rac < 1000"
    import re
    match = re.match(r'(\w+)\s*(<|>|<=|>=|==|!=)\s*(\d+\.?\d*)', condition)
    if not match:
        return False
    
    metric_name, operator, value = match.groups()
    metric_value = metrics.get(metric_name, 0)
    value = float(value)
    
    if operator == '<':
        return metric_value < value
    elif operator == '>':
        return metric_value > value
    elif operator == '<=':
        return metric_value <= value
    elif operator == '>=':
        return metric_value >= value
    elif operator == '==':
        return abs(metric_value - value) < 0.01
    elif operator == '!=':
        return abs(metric_value - value) >= 0.01
    return False

def get_alert_history(limit=100):
    """Get alert history from database"""
    try:
        with get_db_connection() as conn:
            # Create alerts table if it doesn't exist
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_type TEXT NOT NULL,
                    message TEXT,
                    metric_value REAL,
                    threshold REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    acknowledged BOOLEAN DEFAULT 0
                )
            """)
            conn.commit()
            
            cursor = conn.execute(
                "SELECT * FROM alerts ORDER BY created_at DESC LIMIT ?",
                (limit,)
            )
            alerts = []
            for row in cursor.fetchall():
                alerts.append({
                    'id': row[0],
                    'alert_type': row[1],
                    'message': row[2],
                    'metric_value': row[3],
                    'threshold': row[4],
                    'created_at': row[5],
                    'acknowledged': bool(row[6])
                })
            return jsonify({"alerts": alerts})
    except Exception as e:
        logger.exception(f"Error getting alert history: {e}")
        return jsonify({"error": str(e), "alerts": []}), 500

def acknowledge_alert(alert_id):
    """Mark an alert as acknowledged"""
    try:
        with get_db_connection() as conn:
            conn.execute(
                "UPDATE alerts SET acknowledged = 1 WHERE id = ?",
                (alert_id,)
            )
            conn.commit()
            return jsonify({"status": "Success", "message": "Alert acknowledged"})
    except Exception as e:
        logger.exception(f"Error acknowledging alert: {e}")
        return jsonify({"error": str(e)}), 500
