"""Logs API endpoints"""
from flask import Response, request
import subprocess
import os
import logging

logger = logging.getLogger(__name__)

def get_logs():
    """Get BOINC logs with optional filtering"""
    try:
        level = request.args.get('level', 'all')
        search = request.args.get('search', '').lower()
        
        try:
            result = subprocess.run(
                ["journalctl", "-u", "boinc-client", "--no-pager", "-n", "5000"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                log_file = "/var/lib/boinc/stdoutdae.txt"
                if os.path.exists(log_file):
                    with open(log_file, 'r', errors='ignore') as f:
                        lines = f.readlines()
                else:
                    return Response("No logs available.", mimetype='text/plain'), 404
            else:
                lines = result.stdout.split('\n')
            
        except subprocess.TimeoutExpired:
            return Response("Timeout reading logs.", mimetype='text/plain'), 500
        except FileNotFoundError:
            return Response("journalctl command not found.", mimetype='text/plain'), 500
        
        if level != 'all':
            lines = [l for l in lines if level in l.upper()]
        if search:
            lines = [l for l in lines if search in l.lower()]
        
        content = '\n'.join(lines[-1000:])
        return Response(content, mimetype='text/plain')
    except Exception as e:
        logger.exception(f"Error reading logs: {e}")
        return Response(f"Error reading logs: {e}", mimetype='text/plain'), 500

def get_task_logs():
    """Get BOINC logs filtered for a specific task"""
    try:
        task_name = request.args.get('task_name', '')
        project_url = request.args.get('project_url', '')
        level = request.args.get('level', 'all')
        search = request.args.get('search', '').lower()
        
        if not task_name:
            return Response("Task name is required", mimetype='text/plain'), 400
        
        task_parts = task_name.split('_')
        search_terms = [task_parts[0]] if task_parts else [task_name]
        if len(task_parts) > 1:
            search_terms.append(task_parts[-1])
        search_terms.append(task_name)
        
        try:
            result = subprocess.run(
                ["journalctl", "-u", "boinc-client", "--no-pager", "-n", "5000"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return Response("No logs available.", mimetype='text/plain'), 404
            
            lines = result.stdout.split('\n')
            
        except subprocess.TimeoutExpired:
            return Response("Timeout reading logs.", mimetype='text/plain'), 500
        except FileNotFoundError:
            return Response("journalctl command not found.", mimetype='text/plain'), 500
        
        filtered_lines = []
        for line in lines:
            line_lower = line.lower()
            if any(term.lower() in line_lower for term in search_terms):
                if level == 'all' or level in line.upper():
                    if not search or search in line_lower:
                        filtered_lines.append(line)
        
        content = '\n'.join(filtered_lines[-500:])
        return Response(content, mimetype='text/plain')
    except Exception as e:
        logger.exception(f"Error reading task logs: {e}")
        return Response(f"Error reading logs: {e}", mimetype='text/plain'), 500

def export_logs():
    """Export logs as downloadable file"""
    try:
        level = request.args.get('level', 'all')
        search = request.args.get('search', '')
        
        try:
            result = subprocess.run(
                ["journalctl", "-u", "boinc-client", "--no-pager", "-n", "10000"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                log_file = "/var/lib/boinc/stdoutdae.txt"
                if os.path.exists(log_file):
                    with open(log_file, 'r', errors='ignore') as f:
                        lines = f.readlines()
                else:
                    return Response("No logs available.", mimetype='text/plain'), 404
            else:
                lines = result.stdout.split('\n')
            
        except subprocess.TimeoutExpired:
            return Response("Timeout reading logs.", mimetype='text/plain'), 500
        except FileNotFoundError:
            return Response("journalctl command not found.", mimetype='text/plain'), 500
        
        if level != 'all':
            lines = [l for l in lines if level in l.upper()]
        if search:
            lines = [l for l in lines if search.lower() in l.lower()]
        
        content = '\n'.join(lines)
        import time
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        filename = f"boinc_logs_{timestamp}.txt"
        
        return Response(
            content,
            mimetype='text/plain',
            headers={'Content-Disposition': f'attachment; filename={filename}'}
        )
    except Exception as e:
        logger.exception(f"Error exporting logs: {e}")
        return Response(f"Error exporting logs: {e}", mimetype='text/plain'), 500
