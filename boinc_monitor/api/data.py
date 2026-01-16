"""Data API endpoint with caching"""
from flask import jsonify
import re
import time
import subprocess
import logging
from ..utils.boinc import run_boinc_cmd
from ..utils.hardware import get_hw_metrics, get_gpu_temp, get_gpu_utilization
from ..utils.helpers import get_kwh_price, format_time
from ..utils.database import get_db_connection
from ..utils.paths import DB_PATH

logger = logging.getLogger(__name__)

def get_data(cache=None):
    """Get current BOINC data with optional caching"""
    # Check cache first
    if cache:
        cached = cache.get('data_endpoint')
        if cached is not None:
            return cached
    
    raw_tasks = run_boinc_cmd(["--get_tasks"])
    raw_projects = run_boinc_cmd(["--get_project_status"])
    kwh_price = get_kwh_price()
    cpu_t, sys_pwr = get_hw_metrics()
    gpu_t = get_gpu_temp()
    gpu_util_pct = get_gpu_utilization()
    
    cpu_tasks, gpu_tasks = [], []
    completed_ready_count = 0
    total_memory_mb = 0.0
    queued_tasks_count = 0
    failed_tasks_count = 0
    running_tasks_count = 0
    suspended_tasks_count = 0
    elapsed_times = []
    all_tasks_estimated_remaining = []
    
    for block in raw_tasks.split("-----------"):
        state_match = re.search(r"state: (.*)", block)
        ready_match = re.search(r"ready to report: (.*)", block)
        if state_match:
            state = state_match.group(1).strip()
            if ready_match:
                ready = ready_match.group(1).strip().lower()
                if state == "completed" and ready == "yes":
                    completed_ready_count += 1
            if state == "compute_error":
                failed_tasks_count += 1
            if state == "downloaded":
                if "active_task_state: EXECUTING" not in block and "active_task_state: SUSPENDED" not in block:
                    queued_tasks_count += 1
        
        if "active_task_state: EXECUTING" in block or "active_task_state: SUSPENDED" in block:
            active_state_match = re.search(r"active_task_state: (.*)", block)
            active_state = active_state_match.group(1).strip() if active_state_match else "UNKNOWN"
            is_suspended = (active_state == "SUSPENDED")
            if active_state == "EXECUTING":
                running_tasks_count += 1
            elif active_state == "SUSPENDED":
                suspended_tasks_count += 1
            
            res = re.search(r"resources: (.*)", block).group(1) if re.search(r"resources: (.*)", block) else ""
            try:
                name = re.search(r"name: (.*)", block).group(1)
                name_short = name[:40] if len(name) > 40 else name
                pct = float(re.search(r"fraction done: (.*)", block).group(1)) * 100
                task_id = name
                project_url_match = re.search(r"project URL: (.*)", block)
                project_url = project_url_match.group(1).strip() if project_url_match else ""
                elapsed_time_match = re.search(r"current CPU time: (.*)", block)
                elapsed_time_raw = elapsed_time_match.group(1).strip() if elapsed_time_match else ""
                elapsed_time = format_time(elapsed_time_raw) if elapsed_time_raw else ""
                if elapsed_time_raw:
                    try:
                        elapsed_times.append(float(elapsed_time_raw))
                    except (ValueError, TypeError):
                        pass
                
                estimated_remaining_match = re.search(r"estimated CPU time remaining: (.*)", block)
                estimated_remaining_raw = estimated_remaining_match.group(1).strip() if estimated_remaining_match else ""
                estimated_remaining = format_time(estimated_remaining_raw) if estimated_remaining_raw else ""
                if estimated_remaining_raw:
                    try:
                        est_remaining = float(estimated_remaining_raw)
                        all_tasks_estimated_remaining.append(est_remaining)
                    except (ValueError, TypeError):
                        pass
                
                elapsed_task_time_match = re.search(r"elapsed task time: (.*)", block)
                elapsed_task_time_raw = elapsed_task_time_match.group(1).strip() if elapsed_task_time_match else ""
                gpu_time = format_time(elapsed_task_time_raw) if elapsed_task_time_raw else ""
                
                report_deadline_match = re.search(r"report deadline: (.*)", block)
                report_deadline = report_deadline_match.group(1).strip() if report_deadline_match else ""
                received_time_match = re.search(r"received: (.*)", block)
                received_time = received_time_match.group(1).strip() if received_time_match else ""
                
                working_set_match = re.search(r"working set size:\s+([0-9.]+)\s+(MB|GB|KB)", block)
                memory_usage = ""
                memory_mb = 0
                if working_set_match:
                    try:
                        size_val = float(working_set_match.group(1).strip())
                        size_unit = working_set_match.group(2).strip().upper()
                        if size_val < 0:
                            logger.warning(f"Negative memory value detected: {size_val}, skipping")
                            memory_mb = 0
                        else:
                            if size_unit == "GB":
                                memory_mb = size_val * 1024
                            elif size_unit == "KB":
                                memory_mb = size_val / 1024
                            else:
                                memory_mb = size_val
                            if memory_mb >= 1024:
                                memory_usage = f"{memory_mb/1024:.2f} GB"
                            else:
                                memory_usage = f"{memory_mb:.0f} MB"
                    except (ValueError, IndexError) as e:
                        logger.debug(f"Error parsing memory value: {e}")
                        memory_mb = 0
                
                task = {
                    "name": name_short,
                    "name_full": name,
                    "pct": round(pct, 2),
                    "id": task_id,
                    "project_url": project_url,
                    "elapsed_time": elapsed_time,
                    "estimated_remaining": estimated_remaining,
                    "gpu_time": gpu_time,
                    "report_deadline": report_deadline,
                    "received_time": received_time,
                    "resources": res,
                    "memory_usage": memory_usage,
                    "memory_mb": memory_mb,
                    "is_suspended": is_suspended
                }
                total_memory_mb += memory_mb
                
                if "GPU" in res.upper():
                    gpu_tasks.append(task)
                else:
                    cpu_tasks.append(task)
            except Exception as e:
                logger.debug(f"Error parsing task block: {e}")
                continue

    project_urls = re.findall(r"project URL: (.*)", raw_projects)
    active_projects_count = len(set(project_urls))
    
    disk_matches = re.findall(r"disk usage: (.*)", raw_projects)
    total_disk_gb = 0.0
    for disk in disk_matches:
        match = re.search(r'(\d+\.?\d*)\s*(GB|MB)', disk)
        if match:
            val = float(match.group(1))
            unit = match.group(2)
            if unit == "GB":
                total_disk_gb += val
            else:
                total_disk_gb += val / 1024
    
    credit_matches = re.findall(r"host_total_credit: (.*)", raw_projects)
    total_credits = sum(float(x) for x in credit_matches if x.strip())
    
    network_upload_pending = "trickle upload pending: yes" in raw_projects or "scheduler RPC pending: yes" in raw_projects
    network_download_pending = "master fetch pending: yes" in raw_projects
    
    load_avg = 0.0
    try:
        with open('/proc/loadavg', 'r') as f:
            load_avg = float(f.read().split()[0])
    except (FileNotFoundError, ValueError, IndexError):
        pass
    
    cpu_util_pct = 0.0
    try:
        import os
        cpu_count = os.cpu_count() or 1
        cpu_util_pct = min(100.0, (running_tasks_count / cpu_count) * 100)
    except:
        pass
    
    rac = sum(float(x) for x in re.findall(r"host_expavg_credit: (.*)", raw_projects))
    rac_per_watt = (rac / sys_pwr) if sys_pwr > 0 else 0.0
    daily_cost_val = sys_pwr / 1000 * 24 * kwh_price
    cost_per_credit = (daily_cost_val / (rac * 24)) if rac > 0 else 0.0
    
    total_active_tasks = running_tasks_count + suspended_tasks_count
    running_vs_suspended_ratio = (running_tasks_count / suspended_tasks_count) if suspended_tasks_count > 0 else (running_tasks_count if running_tasks_count > 0 else 0)
    
    avg_task_duration_sec = sum(elapsed_times) / len(elapsed_times) if elapsed_times else 0.0
    avg_task_duration = format_time(str(avg_task_duration_sec)) if avg_task_duration_sec > 0 else "N/A"
    
    max_estimated_remaining = max(all_tasks_estimated_remaining) if all_tasks_estimated_remaining else 0.0
    time_until_all_complete = format_time(str(max_estimated_remaining)) if max_estimated_remaining > 0 else "N/A"
    
    tasks_completed_today = 0
    try:
        with get_db_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS task_completions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_name TEXT NOT NULL,
                    project_url TEXT,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            
            cursor = conn.execute(
                "SELECT COUNT(*) FROM task_completions WHERE DATE(completed_at) = DATE('now')"
            )
            tasks_completed_today = cursor.fetchone()[0]
    except Exception as e:
        logger.debug(f"Error querying tasks completed today: {e}")
        tasks_completed_today = 0
    
    try:
        with get_db_connection() as conn:
            completed_tasks = []
            for block in raw_tasks.split("-----------"):
                if "active_task_state: COMPLETED" in block or "state: completed" in block:
                    name_match = re.search(r"name: (.*)", block)
                    project_match = re.search(r"project URL: (.*)", block)
                    if name_match:
                        task_name = name_match.group(1).strip()
                        project_url = project_match.group(1).strip() if project_match else ""
                        completed_tasks.append((task_name, project_url))
            
            for task_name, project_url in completed_tasks:
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM task_completions WHERE task_name = ? AND project_url = ?",
                    (task_name, project_url)
                )
                if cursor.fetchone()[0] == 0:
                    conn.execute(
                        "INSERT INTO task_completions (task_name, project_url) VALUES (?, ?)",
                        (task_name, project_url)
                    )
            conn.commit()
    except Exception as e:
        logger.debug(f"Error tracking task completions: {e}")
    
    boinc_uptime = "N/A"
    try:
        result = subprocess.run(
            ["systemctl", "show", "boinc-client.service", "--property=ActiveEnterTimestamp", "--value"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False
        )
        if result.returncode == 0 and result.stdout.strip():
            from datetime import datetime
            timestamp_str = result.stdout.strip()
            try:
                parts = timestamp_str.split()
                if len(parts) >= 3:
                    date_time_str = ' '.join(parts[1:3])
                    service_start = datetime.strptime(date_time_str, '%Y-%m-%d %H:%M:%S')
                    now = datetime.now()
                    uptime_seconds = (now - service_start).total_seconds()
                    boinc_uptime = format_time(str(uptime_seconds))
            except (ValueError, IndexError) as e:
                logger.debug(f"Error parsing BOINC uptime: {e}")
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
        logger.debug(f"Error getting BOINC uptime: {e}")
    
    network_status = "Active" if (network_upload_pending or network_download_pending) else "Idle"
    if network_upload_pending and network_download_pending:
        network_status = "Up/Down"
    elif network_upload_pending:
        network_status = "Uploading"
    elif network_download_pending:
        network_status = "Downloading"
    
    data = {
        "time": time.strftime('%H:%M:%S'),
        "rac": f"{rac:,.0f}",
        "cpu_tasks": cpu_tasks,
        "gpu_tasks": gpu_tasks,
        "cpu_temp": f"{cpu_t:.1f}°C",
        "gpu_temp": f"{gpu_t:.1f}°C",
        "power": f"{sys_pwr:.0f}W",
        "daily_cost": f"${(sys_pwr/1000*24*kwh_price):.2f}",
        "cpu_jobs": len(cpu_tasks),
        "gpu_jobs": len(gpu_tasks),
        "completed_ready": completed_ready_count,
        "total_memory_mb": total_memory_mb,
        "rac_per_watt": f"{rac_per_watt:.2f}",
        "active_projects_count": active_projects_count,
        "tasks_completed_today": tasks_completed_today,
        "queued_tasks_count": queued_tasks_count,
        "disk_usage_gb": f"{total_disk_gb:.2f}",
        "cpu_util_pct": f"{cpu_util_pct:.1f}",
        "gpu_util_pct": f"{gpu_util_pct:.1f}",
        "load_avg": f"{load_avg:.2f}",
        "total_credits": f"{total_credits:,.0f}",
        "running_vs_suspended_ratio": f"{running_vs_suspended_ratio:.2f}",
        "running_tasks_count": running_tasks_count,
        "suspended_tasks_count": suspended_tasks_count,
        "boinc_uptime": boinc_uptime,
        "failed_tasks_count": failed_tasks_count,
        "avg_task_duration": avg_task_duration,
        "time_until_all_complete": time_until_all_complete,
        "cost_per_credit": f"${cost_per_credit:.6f}",
        "network_status": network_status
    }
    
    # Cache the result
    if cache:
        cache.set('data_endpoint', data, timeout=8)
    
    return jsonify(data)
