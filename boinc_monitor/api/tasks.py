"""Task management API with filtering, search, and bulk operations"""
from flask import jsonify, request
import re
import logging
from ..utils.boinc import run_boinc_cmd

logger = logging.getLogger(__name__)

def get_tasks():
    """Get list of all BOINC tasks with optional filtering"""
    try:
        raw_tasks = run_boinc_cmd(["--get_tasks"])
        if not raw_tasks or "can't connect" in raw_tasks:
            return jsonify({"error": "Cannot connect to BOINC client", "tasks": []}), 500
        
        tasks = []
        blocks = raw_tasks.split("-----------")
        
        for block in blocks:
            if "name:" in block:
                task = {}
                
                name_match = re.search(r"name: (.*)", block)
                if name_match:
                    task['name'] = name_match.group(1).strip()
                
                project_match = re.search(r"project URL: (.*)", block)
                if project_match:
                    task['project'] = project_match.group(1).strip()
                
                state_match = re.search(r"state: (.*)", block)
                if state_match:
                    task['state'] = state_match.group(1).strip()
                
                active_state_match = re.search(r"active_task_state: (.*)", block)
                if active_state_match:
                    task['active_state'] = active_state_match.group(1).strip()
                
                ready_match = re.search(r"ready to report: (.*)", block, re.IGNORECASE)
                if ready_match:
                    task['ready_to_report'] = ready_match.group(1).strip().lower() == 'yes'
                
                if task.get('name'):
                    tasks.append(task)
        
        # Enhanced: Apply filters from query params
        filter_state = request.args.get('filter', 'all')
        search_term = request.args.get('search', '').lower()
        
        if filter_state != 'all':
            if filter_state == 'executing':
                tasks = [t for t in tasks if t.get('active_state') == 'EXECUTING']
            elif filter_state == 'suspended':
                tasks = [t for t in tasks if t.get('active_state') == 'SUSPENDED']
            else:
                tasks = [t for t in tasks if t.get('state') == filter_state]
        
        if search_term:
            tasks = [t for t in tasks if search_term in t.get('name', '').lower() or 
                    search_term in t.get('project', '').lower()]
        
        return jsonify({"tasks": tasks})
    except Exception as e:
        logger.exception(f"Error getting tasks: {e}")
        return jsonify({"error": f"Failed to get tasks: {str(e)}", "tasks": []}), 500

def bulk_task_operation(task_names, action):
    """Perform bulk operation on multiple tasks"""
    # Enhanced: Bulk operations
    results = []
    for task_name in task_names:
        try:
            # Find task and perform action
            raw_tasks = run_boinc_cmd(["--get_tasks"])
            for block in raw_tasks.split("-----------"):
                if task_name in block:
                    wu_name_match = re.search(r"WU name: (.*)", block)
                    if wu_name_match:
                        wu_name = wu_name_match.group(1).strip()
                        if action == 'suspend':
                            run_boinc_cmd(["--task", wu_name, "suspend"])
                        elif action == 'resume':
                            run_boinc_cmd(["--task", wu_name, "resume"])
                        elif action == 'abort':
                            run_boinc_cmd(["--abort_task", wu_name])
                        results.append({"task": task_name, "status": "success"})
                        break
        except Exception as e:
            results.append({"task": task_name, "status": "error", "error": str(e)})
    return results
