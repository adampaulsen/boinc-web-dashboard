"""Route registration with rate limiting and API versioning"""
from flask import render_template_string, jsonify, request
import logging
from .utils.auth import create_auth_decorator
from .utils.boinc import run_boinc_cmd, get_applications
from .utils.helpers import get_kwh_price, get_xml_val, read_app_config
from .utils.paths import PREFS_FILE, CONFIG_FILE, GLOBAL_PREFS_OVERRIDE
from .utils.config import load_config
from .api import data, history, statistics, control, config, services, tasks, backup, logs, export, settings, alerts
import re

logger = logging.getLogger(__name__)

def register_routes(app, cache, limiter, socketio):
    """Register all routes with rate limiting and API versioning"""
    
    # Create auth decorator
    requires_auth = create_auth_decorator(
        app.config['ADMIN_USER'],
        app.config['ADMIN_PASS']
    )
    
    # Helper to add deprecation warning
    def add_deprecation_warning(response):
        """Add deprecation warning header for old API endpoints"""
        if hasattr(response, 'headers'):
            response.headers['X-API-Deprecated'] = 'true'
            response.headers['X-API-Deprecation-Message'] = 'This endpoint is deprecated. Use /api/v1/ instead.'
        return response
    
    # Main dashboard route
    @app.route('/')
    def index():
        from .templates.dashboard import HTML_DASHBOARD
        return render_template_string(HTML_DASHBOARD)
    
    # Health check (no auth, no rate limit)
    @app.route('/health')
    def health_check():
        import time
        import subprocess
        from .utils.boinc import run_boinc_cmd
        from .utils.hardware import get_hw_metrics
        from .utils.database import get_db_connection
        
        health_status = {
            "status": "healthy",
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "checks": {}
        }
        
        try:
            result = run_boinc_cmd(["--client_version"])
            health_status["checks"]["boinc"] = "ok" if result and result.strip() else "error"
            if not health_status["checks"]["boinc"] == "ok":
                health_status["status"] = "degraded"
        except Exception as e:
            health_status["checks"]["boinc"] = f"error: {str(e)}"
            health_status["status"] = "degraded"
        
        try:
            with get_db_connection() as conn:
                conn.execute("SELECT 1")
            health_status["checks"]["database"] = "ok"
        except Exception as e:
            health_status["checks"]["database"] = f"error: {str(e)}"
            health_status["status"] = "degraded"
        
        try:
            cpu_t, _ = get_hw_metrics()
            health_status["checks"]["hardware"] = "ok" if cpu_t > 0 else "warning"
            if cpu_t == 0:
                health_status["status"] = "degraded"
        except Exception as e:
            health_status["checks"]["hardware"] = f"error: {str(e)}"
        
        status_code = 200 if health_status["status"] == "healthy" else 503
        return jsonify(health_status), status_code
    
    # Data endpoint with caching and rate limiting
    @app.route('/data')
    @requires_auth
    @limiter.limit("12 per minute")
    def get_data_route():
        return data.get_data(cache)
    
    # API v1 routes (new, preferred)
    @app.route('/api/v1/data')
    @requires_auth
    @limiter.limit("12 per minute")
    def get_data_v1():
        return data.get_data(cache)
    
    @app.route('/api/v1/history')
    @limiter.limit("30 per minute")
    def get_history_v1():
        return history.get_history()
    
    @app.route('/api/v1/statistics')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_statistics_v1():
        return statistics.get_statistics()
    
    @app.route('/api/v1/export/csv')
    @requires_auth
    @limiter.limit("10 per minute")
    def export_csv_v1():
        return export.export_csv()
    
    @app.route('/api/v1/export/json')
    @requires_auth
    @limiter.limit("10 per minute")
    def export_json_v1():
        return export.export_json()
    
    @app.route('/api/v1/save_settings', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def save_settings_v1():
        return settings.save_settings()
    
    @app.route('/api/v1/control', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def control_v1():
        return control.control()
    
    @app.route('/api/v1/save_alert_settings', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def save_alert_settings_v1():
        return alerts.save_alert_settings()
    
    @app.route('/api/v1/save_app_config', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def save_app_config_v1():
        return settings.save_app_config()
    
    @app.route('/api/v1/test_discord_webhook', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def test_discord_webhook_v1():
        return alerts.test_discord_webhook()
    
    @app.route('/api/v1/logs')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_logs_v1():
        return logs.get_logs()
    
    @app.route('/api/v1/logs/task')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_task_logs_v1():
        return logs.get_task_logs()
    
    @app.route('/api/v1/logs/export')
    @requires_auth
    @limiter.limit("10 per minute")
    def export_logs_v1():
        return logs.export_logs()
    
    @app.route('/api/v1/services/status')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_services_status_v1():
        return services.get_services_status()
    
    @app.route('/api/v1/services/<service_name>/<action>', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def service_control_v1(service_name, action):
        return services.service_control(service_name, action)
    
    @app.route('/api/v1/services/<service_name>/logs')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_service_logs_v1(service_name):
        return services.get_service_logs(service_name)
    
    @app.route('/api/v1/task/<path:url>/<path:task_name>/<action>', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def task_control_v1(url, task_name, action):
        import re
        from .utils.boinc import run_boinc_cmd
        
        allowed_actions = ['suspend', 'resume', 'abort']
        if action not in allowed_actions:
            return jsonify({"error": f"Action {action} not allowed"}), 400
        
        try:
            raw_tasks = run_boinc_cmd(["--get_tasks"])
            if not raw_tasks or "can't connect" in raw_tasks:
                return jsonify({"error": "Cannot connect to BOINC client"}), 500
            
            blocks = raw_tasks.split("-----------")
            task_found = False
            
            for block in blocks:
                if url in block and task_name in block:
                    name_match = re.search(r"name: (.*)", block)
                    if name_match and name_match.group(1).strip() == task_name:
                        project_match = re.search(r"project URL: (.*)", block)
                        if project_match and url in project_match.group(1).strip():
                            wu_name_match = re.search(r"WU name: (.*)", block)
                            if wu_name_match:
                                wu_name = wu_name_match.group(1).strip()
                                task_found = True
                                
                                if action == 'suspend':
                                    cmd = ["--task", wu_name, "suspend"]
                                elif action == 'resume':
                                    cmd = ["--task", wu_name, "resume"]
                                elif action == 'abort':
                                    cmd = ["--abort_task", wu_name]
                                
                                result = run_boinc_cmd(cmd)
                                if result and "can't connect" not in result:
                                    logger.info(f"Successfully {action}ed task {task_name}")
                                    return jsonify({"status": "Success", "message": f"Task {action}ed successfully"})
                                else:
                                    return jsonify({"error": f"Failed to {action} task: {result}"}), 500
                            break
            
            if not task_found:
                return jsonify({"error": "Task not found"}), 404
                
        except Exception as e:
            logger.exception(f"Error controlling task: {e}")
            return jsonify({"error": f"Failed to {action} task: {str(e)}"}), 500
        
        return jsonify({"error": "Task not found"}), 404
    
    @app.route('/api/v1/tasks')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_tasks_v1():
        return tasks.get_tasks()
    
    @app.route('/api/v1/tasks/bulk', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def bulk_task_operation_v1():
        """Enhanced: Bulk task operations"""
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        d = request.json
        task_names = d.get('task_names', [])
        action = d.get('action', '').strip().lower()
        
        if action not in ['suspend', 'resume', 'abort']:
            return jsonify({"error": "Invalid action"}), 400
        
        results = tasks.bulk_task_operation(task_names, action)
        return jsonify({"results": results})
    
    @app.route('/api/v1/config/view/<config_type>')
    @requires_auth
    @limiter.limit("30 per minute")
    def view_config_v1(config_type):
        return config.view_config(config_type)
    
    @app.route('/api/v1/backup/info')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_backup_info_v1():
        return backup.get_backup_info()
    
    @app.route('/api/v1/backup/list')
    @requires_auth
    @limiter.limit("30 per minute")
    def list_backups_v1():
        return backup.get_backup_info()
    
    @app.route('/api/v1/backup/create', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def create_backup_v1():
        return backup.create_backup()
    
    @app.route('/api/v1/backup/restore/<backup_name>', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def restore_backup_v1(backup_name):
        return backup.restore_backup(backup_name)
    
    @app.route('/api/v1/backup/download/<backup_name>')
    @requires_auth
    @limiter.limit("10 per minute")
    def download_backup_v1(backup_name):
        return backup.download_backup(backup_name)
    
    @app.route('/api/v1/backup/delete/<backup_name>', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def delete_backup_v1(backup_name):
        return backup.delete_backup(backup_name)
    
    @app.route('/api/v1/database/info')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_database_info_v1():
        import os
        from .utils.database import get_db_connection
        from .utils.paths import DB_PATH
        
        try:
            if not os.path.exists(DB_PATH):
                return jsonify({
                    "size_mb": 0,
                    "record_count": 0,
                    "min_date": None,
                    "max_date": None
                })
            
            size_bytes = os.path.getsize(DB_PATH)
            size_mb = round(size_bytes / (1024 * 1024), 2)
            
            with get_db_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM history")
                record_count = cursor.fetchone()[0]
                
                cursor = conn.execute("SELECT MIN(timestamp), MAX(timestamp) FROM history")
                result = cursor.fetchone()
                min_date = result[0] if result[0] else None
                max_date = result[1] if result[1] else None
                
                return jsonify({
                    "size_mb": size_mb,
                    "record_count": record_count,
                    "min_date": min_date,
                    "max_date": max_date
                })
        except Exception as e:
            logger.exception(f"Error getting database info: {e}")
            return jsonify({
                "error": f"Failed to get database info: {str(e)}",
                "size_mb": 0,
                "record_count": 0,
                "min_date": None,
                "max_date": None
            }), 500
    
    @app.route('/api/v1/database/cleanup', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def cleanup_database_v1():
        from flask import request
        from .utils.database import cleanup_old_data, get_db_connection
        import os
        from .utils.paths import DB_PATH
        
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        d = request.json
        days = int(d.get('days', 30))
        
        if days < 1 or days > 3650:
            return jsonify({"error": "Days must be between 1 and 3650"}), 400
        
        try:
            deleted = cleanup_old_data(days)
            size_bytes = os.path.getsize(DB_PATH)
            size_mb = round(size_bytes / (1024 * 1024), 2)
            
            return jsonify({
                "status": "Success",
                "message": f"Cleaned up {deleted} old records",
                "new_size_mb": size_mb
            })
        except Exception as e:
            logger.exception(f"Error cleaning up database: {e}")
            return jsonify({"error": f"Failed to cleanup database: {str(e)}"}), 500
    
    # Legacy routes (deprecated, but still work)
    @app.route('/api/history')
    @limiter.limit("30 per minute")
    def get_history_legacy():
        response = history.get_history()
        return add_deprecation_warning(response)
    
    @app.route('/api/export/csv')
    @requires_auth
    @limiter.limit("10 per minute")
    def export_csv_legacy():
        response = export.export_csv()
        return add_deprecation_warning(response)
    
    @app.route('/api/statistics')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_statistics_legacy():
        response = statistics.get_statistics()
        return add_deprecation_warning(response)
    
    @app.route('/api/export/json')
    @requires_auth
    @limiter.limit("10 per minute")
    def export_json_legacy():
        response = export.export_json()
        return add_deprecation_warning(response)
    
    @app.route('/api/save_settings', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def save_settings_legacy():
        response = settings.save_settings()
        return add_deprecation_warning(response)
    
    @app.route('/api/control', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def control_legacy():
        response = control.control()
        return add_deprecation_warning(response)
    
    @app.route('/api/save_alert_settings', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def save_alert_settings_legacy():
        response = alerts.save_alert_settings()
        return add_deprecation_warning(response)
    
    @app.route('/api/save_app_config', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def save_app_config_legacy():
        response = settings.save_app_config()
        return add_deprecation_warning(response)
    
    @app.route('/api/test_discord_webhook', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def test_discord_webhook_legacy():
        response = alerts.test_discord_webhook()
        return add_deprecation_warning(response)
    
    @app.route('/api/logs')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_logs_legacy():
        response = logs.get_logs()
        return add_deprecation_warning(response)
    
    @app.route('/api/logs/task')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_task_logs_legacy():
        response = logs.get_task_logs()
        return add_deprecation_warning(response)
    
    @app.route('/api/logs/export')
    @requires_auth
    @limiter.limit("10 per minute")
    def export_logs_legacy():
        response = logs.export_logs()
        return add_deprecation_warning(response)
    
    @app.route('/api/services/status')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_services_status_legacy():
        response = services.get_services_status()
        return add_deprecation_warning(response)
    
    @app.route('/api/services/<service_name>/<action>', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def service_control_legacy(service_name, action):
        response = services.service_control(service_name, action)
        return add_deprecation_warning(response)
    
    @app.route('/api/services/<service_name>/logs')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_service_logs_legacy(service_name):
        response = services.get_service_logs(service_name)
        return add_deprecation_warning(response)
    
    @app.route('/api/task/<path:url>/<path:task_name>/<action>', methods=['POST'])
    @requires_auth
    @limiter.limit("10 per minute")
    def task_control_legacy(url, task_name, action):
        # Reuse v1 implementation
        return task_control_v1(url, task_name, action)
    
    @app.route('/api/tasks')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_tasks_legacy():
        response = tasks.get_tasks()
        return add_deprecation_warning(response)
    
    @app.route('/api/config/view/<config_type>')
    @requires_auth
    @limiter.limit("30 per minute")
    def view_config_legacy(config_type):
        response = config.view_config(config_type)
        return add_deprecation_warning(response)
    
    @app.route('/api/backup/info')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_backup_info_legacy():
        response = backup.get_backup_info()
        return add_deprecation_warning(response)
    
    @app.route('/api/backup/list')
    @requires_auth
    @limiter.limit("30 per minute")
    def list_backups_legacy():
        response = backup.get_backup_info()
        return add_deprecation_warning(response)
    
    @app.route('/api/backup/create', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def create_backup_legacy():
        response = backup.create_backup()
        return add_deprecation_warning(response)
    
    @app.route('/api/backup/restore/<backup_name>', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def restore_backup_legacy(backup_name):
        response = backup.restore_backup(backup_name)
        return add_deprecation_warning(response)
    
    @app.route('/api/backup/download/<backup_name>')
    @requires_auth
    @limiter.limit("10 per minute")
    def download_backup_legacy(backup_name):
        response = backup.download_backup(backup_name)
        return add_deprecation_warning(response)
    
    @app.route('/api/backup/delete/<backup_name>', methods=['POST'])
    @requires_auth
    @limiter.limit("5 per minute")
    def delete_backup_legacy(backup_name):
        response = backup.delete_backup(backup_name)
        return add_deprecation_warning(response)
    
    @app.route('/api/database/info')
    @requires_auth
    @limiter.limit("30 per minute")
    def get_database_info_legacy():
        response = get_database_info_v1()
        return add_deprecation_warning(response)
    
    # Admin and statistics pages
    @app.route('/admin')
    @requires_auth
    @limiter.limit("30 per minute")
    def admin():
        from .templates.admin import HTML_ADMIN
        raw_projects = run_boinc_cmd(["--get_project_status"])
        projects = []
        blocks = raw_projects.split("-----------")
        for block in blocks:
            if "name:" in block and "master URL:" in block:
                name_match = re.search(r"name: (.*)", block)
                url_match = re.search(r"master URL: (.*)", block)
                resource_share_match = re.search(r"resource share: (.*)", block)
                user_credit_match = re.search(r"user_total_credit: (.*)", block)
                host_credit_match = re.search(r"host_total_credit: (.*)", block)
                suspended_match = re.search(r"suspended via GUI: (.*)", block)
                
                if name_match and url_match:
                    proj = (
                        name_match.group(1).strip(),
                        url_match.group(1).strip(),
                        resource_share_match.group(1).strip() if resource_share_match else "100.0",
                        user_credit_match.group(1).strip() if user_credit_match else "0",
                        host_credit_match.group(1).strip() if host_credit_match else "0",
                        suspended_match.group(1).strip().lower() == "yes" if suspended_match else False
                    )
                    projects.append(proj)
        
        if not projects:
            projects = [(n, u, "100.0", "0", "0", False) for n, u in re.findall(r"name: (.*)\n\s+master URL: (.*)", raw_projects)]
        
        alert_config = load_config()
        applications = get_applications()
        app_config = read_app_config()
        
        max_bytes_sec_up = "0"
        max_bytes_sec_down = "0"
        cpu_scheduling_period_minutes = "60"
        try:
            import xml.etree.ElementTree as ET
            if os.path.exists(GLOBAL_PREFS_OVERRIDE):
                tree = ET.parse(GLOBAL_PREFS_OVERRIDE)
                root = tree.getroot()
                max_bytes_sec_up_elem = root.find(".//max_bytes_sec_up")
                max_bytes_sec_down_elem = root.find(".//max_bytes_sec_down")
                cpu_scheduling_period_elem = root.find(".//cpu_scheduling_period_minutes")
                if max_bytes_sec_up_elem is not None:
                    max_bytes_sec_up = max_bytes_sec_up_elem.text or "0"
                if max_bytes_sec_down_elem is not None:
                    max_bytes_sec_down = max_bytes_sec_down_elem.text or "0"
                if cpu_scheduling_period_elem is not None:
                    cpu_scheduling_period_minutes = cpu_scheduling_period_elem.text or "60"
        except Exception as e:
            logger.debug(f"Error reading network settings: {e}")
        
        cc_config_content = ""
        global_prefs_content = ""
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    cc_config_content = f.read()
        except Exception as e:
            logger.debug(f"Error reading cc_config.xml: {e}")
            cc_config_content = "Error reading file"
        
        try:
            if os.path.exists(GLOBAL_PREFS_OVERRIDE):
                with open(GLOBAL_PREFS_OVERRIDE, 'r') as f:
                    global_prefs_content = f.read()
        except Exception as e:
            logger.debug(f"Error reading global_prefs_override.xml: {e}")
            global_prefs_content = "Error reading file"
        
        context = {
            "cpu_limit": get_xml_val(PREFS_FILE, "max_ncpus_pct", "100"),
            "ram_limit": get_xml_val(PREFS_FILE, "vm_max_heap_size_mb", "4096"),
            "disk_limit": get_xml_val(PREFS_FILE, "disk_max_used_gb", "100"),
            "buffer": get_xml_val(PREFS_FILE, "work_buf_additional_days", "0.5"),
            "use_gpu": get_xml_val(CONFIG_FILE, "use_all_gpus", "1") == "1",
            "kwh_price": get_kwh_price(),
            "projects": projects,
            "applications": applications,
            "app_config": app_config,
            "gpu_temp_threshold": alert_config.get('GPU_TEMP_THRESHOLD', '75.0'),
            "cpu_temp_threshold": alert_config.get('CPU_TEMP_THRESHOLD', '80.0'),
            "rac_floor": alert_config.get('RAC_FLOOR', '500.0'),
            "discord_webhook": alert_config.get('DISCORD_WEBHOOK', ''),
            "discord_enabled": bool(alert_config.get('DISCORD_WEBHOOK', '')),
            "max_bytes_sec_up": max_bytes_sec_up,
            "max_bytes_sec_down": max_bytes_sec_down,
            "cpu_scheduling_period_minutes": cpu_scheduling_period_minutes,
            "cc_config_content": cc_config_content,
            "global_prefs_content": global_prefs_content
        }
        return render_template_string(HTML_ADMIN, **context)
    
    @app.route('/statistics')
    @requires_auth
    @limiter.limit("30 per minute")
    def statistics():
        from .templates.statistics import HTML_STATISTICS
        return render_template_string(HTML_STATISTICS)
    
    # API Documentation endpoint
    @app.route('/api/docs')
    @requires_auth
    def api_docs():
        from .api.docs import get_api_docs
        return get_api_docs()
    
    logger.info("All routes registered with rate limiting and API versioning")
