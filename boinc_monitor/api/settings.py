"""Settings management API"""
from flask import jsonify, request
import subprocess
import time
import logging
from ..utils.boinc import run_boinc_cmd
from ..utils.helpers import update_xml_file, write_app_config
from ..utils.paths import PRICE_FILE, PREFS_FILE, CONFIG_FILE
from ..utils.validation import validate_numeric_range

logger = logging.getLogger(__name__)

def save_settings():
    """Save engine settings"""
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    d = request.json
    
    try:
        cpu_limit = int(d.get('cpu_limit', 100))
        if not validate_numeric_range(cpu_limit, 1, 100):
            return jsonify({"error": "CPU limit must be between 1 and 100"}), 400
        
        ram_limit = int(d.get('ram_limit', 4096))
        if not validate_numeric_range(ram_limit, 128, 131072):
            return jsonify({"error": "RAM limit must be between 128 and 131072 MB"}), 400
        
        disk_limit = int(d.get('disk_limit', 100))
        if not validate_numeric_range(disk_limit, 1, 10000):
            return jsonify({"error": "Disk limit must be between 1 and 10000 GB"}), 400
        
        buffer = float(d.get('buffer', 0.5))
        if not validate_numeric_range(buffer, 0.1, 10.0):
            return jsonify({"error": "Buffer must be between 0.1 and 10.0 days"}), 400
        
        kwh_price = float(d.get('kwh_price', 0.0828))
        if not validate_numeric_range(kwh_price, 0, 10.0):
            return jsonify({"error": "KWH price must be between 0 and 10.0"}), 400
        
        use_gpu = bool(d.get('use_gpu', False))
    except (ValueError, TypeError) as e:
        return jsonify({"error": f"Invalid input value: {e}"}), 400
    
    try:
        # Save pricing
        with open(PRICE_FILE, "w") as f:
            f.write(str(kwh_price))
        
        cpu_limit_decimal = f"{float(cpu_limit):.6f}"
        
        try:
            total_cores = int(subprocess.run(["nproc"], capture_output=True, text=True).stdout.strip())
            max_cores = max(1, int(total_cores * float(cpu_limit) / 100))
            logger.info(f"System has {total_cores} cores, setting max to {max_cores} cores ({cpu_limit_decimal}%)")
        except:
            max_cores = None
            logger.warning("Could not determine CPU count, using percentage only")
        
        update_xml_file(PREFS_FILE, "global_preferences", None, {
            "max_ncpus_pct": cpu_limit_decimal,
            "vm_max_heap_size_mb": str(ram_limit),
            "disk_max_used_gb": str(disk_limit),
            "work_buf_additional_days": f"{float(buffer):.6f}"
        })
        logger.info(f"Updated global_prefs_override.xml with CPU limit: {cpu_limit_decimal}%")
        
        cc_config_updates = {"use_all_gpus": "1" if use_gpu else "0"}
        if max_cores:
            cc_config_updates["ncpus"] = str(max_cores)
            logger.info(f"Also setting absolute CPU limit in cc_config.xml: {max_cores} cores")
        
        update_xml_file(CONFIG_FILE, "cc_config", "options", cc_config_updates)
        
        result = run_boinc_cmd(["--read_global_prefs_override"])
        if result.strip():
            logger.info(f"boinccmd --read_global_prefs_override output: {result.strip()}")
        else:
            logger.info("Executed boinccmd --read_global_prefs_override (no output)")
        
        result2 = run_boinc_cmd(["--read_cc_config"])
        if result2.strip():
            logger.info(f"boinccmd --read_cc_config output: {result2.strip()}")
        else:
            logger.info("Executed boinccmd --read_cc_config (no output)")
        
        time.sleep(0.5)
        
        try:
            result = subprocess.run(
                ["systemctl", "restart", "boinc-client.service"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False
            )
            if result.returncode == 0:
                logger.info("boinc-client.service restarted successfully after settings change")
                return jsonify({
                    "status": "Success",
                    "message": "Engine settings saved and boinc-client.service restarted."
                })
            else:
                logger.warning(f"Failed to restart boinc-client.service: {result.stderr}")
                return jsonify({
                    "status": "Success",
                    "message": "Settings saved, but failed to restart boinc-client.service. Please restart manually.",
                    "warning": result.stderr
                })
        except subprocess.TimeoutExpired:
            logger.error("Timeout restarting boinc-client.service")
            return jsonify({
                "status": "Success",
                "message": "Settings saved, but service restart timed out. Please restart boinc-client.service manually."
            })
        except Exception as e:
            logger.exception(f"Error restarting boinc-client.service: {e}")
            return jsonify({
                "status": "Success",
                "message": "Settings saved, but failed to restart service. Please restart boinc-client.service manually.",
                "error": str(e)
            })
    except Exception as e:
        logger.exception(f"Error saving settings: {e}")
        return jsonify({"error": "Failed to save settings"}), 500

def save_app_config():
    """Save application CPU configuration"""
    try:
        d = request.get_json()
        app_config = d.get('app_config', {})
        
        if not app_config:
            return jsonify({"error": "No application configuration provided"}), 400
        
        for app_name, cpu_usage in app_config.items():
            try:
                cpu_val = int(float(cpu_usage))
                if not validate_numeric_range(cpu_val, 1, 128):
                    return jsonify({"error": f"CPU usage for {app_name} must be between 1 and 128"}), 400
            except (ValueError, TypeError):
                return jsonify({"error": f"Invalid CPU usage value for {app_name}"}), 400
        
        write_app_config(app_config)
        logger.info(f"Updated app_config.xml with {len(app_config)} applications")
        
        try:
            result = subprocess.run(
                ["systemctl", "restart", "boinc-client.service"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False
            )
            if result.returncode == 0:
                logger.info("boinc-client.service restarted successfully after app_config change")
                return jsonify({
                    "status": "Success",
                    "message": f"Application CPU settings saved for {len(app_config)} application(s) and boinc-client.service restarted."
                })
            else:
                logger.warning(f"Failed to restart boinc-client.service: {result.stderr}")
                return jsonify({
                    "status": "Success",
                    "message": f"Application CPU settings saved, but failed to restart boinc-client.service. Please restart manually.",
                    "warning": result.stderr
                })
        except subprocess.TimeoutExpired:
            logger.warning("Timeout restarting boinc-client.service")
            return jsonify({
                "status": "Success",
                "message": "Application CPU settings saved, but restart timed out. Please restart boinc-client.service manually."
            })
        except Exception as e:
            logger.error(f"Error restarting boinc-client.service: {e}")
            return jsonify({
                "status": "Success",
                "message": "Application CPU settings saved, but failed to restart service. Please restart boinc-client.service manually."
            })
            
    except Exception as e:
        logger.exception(f"Error saving app_config: {e}")
        return jsonify({"error": f"Failed to save application configuration: {str(e)}"}), 500
