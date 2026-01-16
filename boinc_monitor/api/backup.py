"""Backup and restore API"""
from flask import jsonify, request, Response
import os
import tarfile
import time
import logging
from datetime import datetime
from ..utils.paths import PREFS_FILE, CONFIG_FILE, APP_CONFIG_FILE, AUTH_FILE
from ..utils.config import MONITOR_CONFIG

logger = logging.getLogger(__name__)

def get_backup_info():
    """Get backup information"""
    try:
        backup_dir = "/var/lib/boinc/backups"
        os.makedirs(backup_dir, exist_ok=True)
        
        backups = []
        if os.path.exists(backup_dir):
            for filename in sorted(os.listdir(backup_dir), reverse=True):
                if filename.endswith('.tar.gz'):
                    filepath = os.path.join(backup_dir, filename)
                    stat = os.stat(filepath)
                    size_mb = round(stat.st_size / (1024 * 1024), 2)
                    created = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_mtime))
                    backups.append({
                        'name': filename,
                        'created': created,
                        'size_mb': size_mb
                    })
        
        return jsonify({"backups": backups})
    except Exception as e:
        logger.exception(f"Error getting backup info: {e}")
        return jsonify({"error": str(e)}), 500

def create_backup():
    """Create a backup of BOINC configuration files"""
    try:
        backup_dir = "/var/lib/boinc/backups"
        os.makedirs(backup_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"boinc_backup_{timestamp}.tar.gz"
        backup_path = os.path.join(backup_dir, backup_name)
        
        files_to_backup = [
            PREFS_FILE,
            CONFIG_FILE,
            APP_CONFIG_FILE,
            AUTH_FILE,
            MONITOR_CONFIG
        ]
        
        with tarfile.open(backup_path, 'w:gz') as tar:
            for file_path in files_to_backup:
                if os.path.exists(file_path):
                    tar.add(file_path, arcname=os.path.basename(file_path))
        
        os.chmod(backup_path, 0o644)
        size_mb = round(os.path.getsize(backup_path) / (1024 * 1024), 2)
        
        logger.info(f"Backup created: {backup_name} ({size_mb} MB)")
        return jsonify({
            "status": "Success",
            "backup_name": backup_name,
            "size_mb": size_mb
        })
    except Exception as e:
        logger.exception(f"Error creating backup: {e}")
        return jsonify({"error": str(e)}), 500

def restore_backup(backup_name):
    """Restore BOINC configuration from backup"""
    try:
        import shutil
        import tempfile
        
        backup_dir = "/var/lib/boinc/backups"
        backup_path = os.path.join(backup_dir, backup_name)
        
        if not os.path.exists(backup_path):
            return jsonify({"error": "Backup file not found"}), 404
        
        with tarfile.open(backup_path, 'r:gz') as tar:
            with tempfile.TemporaryDirectory() as tmpdir:
                tar.extractall(tmpdir)
                
                file_mapping = {
                    'global_prefs_override.xml': PREFS_FILE,
                    'cc_config.xml': CONFIG_FILE,
                    'app_config.xml': APP_CONFIG_FILE,
                    'gui_rpc_auth.cfg': AUTH_FILE,
                    'boinc-monitor.conf': MONITOR_CONFIG
                }
                
                for backup_filename, target_path in file_mapping.items():
                    source_path = os.path.join(tmpdir, backup_filename)
                    if os.path.exists(source_path):
                        shutil.copy2(source_path, target_path)
                        os.chmod(target_path, 0o644)
                        logger.info(f"Restored {target_path} from backup")
        
        # Restart BOINC services
        try:
            import subprocess
            subprocess.run(['systemctl', 'restart', 'boinc-client.service'], check=False, timeout=10)
            subprocess.run(['systemctl', 'restart', 'boinc-web.service'], check=False, timeout=10)
            subprocess.run(['systemctl', 'restart', 'boinc-alerts.service'], check=False, timeout=10)
        except Exception as e:
            logger.warning(f"Error restarting services: {e}")
        
        logger.info(f"Backup restored: {backup_name}")
        return jsonify({"status": "Success", "message": "Backup restored and services restarted"})
    except Exception as e:
        logger.exception(f"Error restoring backup: {e}")
        return jsonify({"error": str(e)}), 500

def download_backup(backup_name):
    """Download a backup file"""
    try:
        backup_dir = "/var/lib/boinc/backups"
        backup_path = os.path.join(backup_dir, backup_name)
        
        if not os.path.exists(backup_path):
            return jsonify({"error": "Backup file not found"}), 404
        
        def generate():
            with open(backup_path, 'rb') as f:
                while True:
                    chunk = f.read(8192)
                    if not chunk:
                        break
                    yield chunk
        
        return Response(
            generate(),
            mimetype='application/gzip',
            headers={'Content-Disposition': f'attachment; filename={backup_name}'}
        )
    except Exception as e:
        logger.exception(f"Error downloading backup: {e}")
        return jsonify({"error": str(e)}), 500

def delete_backup(backup_name):
    """Delete a backup file"""
    try:
        backup_dir = "/var/lib/boinc/backups"
        backup_path = os.path.join(backup_dir, backup_name)
        
        if not os.path.exists(backup_path):
            return jsonify({"error": "Backup file not found"}), 404
        
        os.remove(backup_path)
        logger.info(f"Backup deleted: {backup_name}")
        return jsonify({"status": "Success", "message": "Backup deleted"})
    except Exception as e:
        logger.exception(f"Error deleting backup: {e}")
        return jsonify({"error": str(e)}), 500
