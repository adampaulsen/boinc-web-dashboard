"""Dashboard template"""
HTML_DASHBOARD = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { background: #0a0a0b; color: #e0e0e0; font-family: sans-serif; margin: 0; padding-bottom: 50px; }
        .nav { background: #161618; padding: 15px; border-bottom: 1px solid #333; display: flex; justify-content: space-between; align-items: center; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; padding: 15px; }
        .card { background: #161618; padding: 15px; border-radius: 8px; border-bottom: 3px solid #4caf50; }
        .card.gpu { border-bottom-color: #ff9800; }
        .card small { font-size: 0.7em; color: #888; text-transform: uppercase; }
        .card b { display: block; font-size: 1.2em; margin-top: 5px; }
        
        .chart-box { background: #161618; margin: 0 15px 20px 15px; padding: 15px; border-radius: 8px; height: 250px; }
        .charts-container { display: flex; gap: 20px; padding: 0 15px; flex-wrap: wrap; }
        .chart-wrapper { flex: 1; min-width: 400px; }
        
        .task-container { display: flex; gap: 20px; padding: 0 15px; flex-wrap: wrap; }
        .task-column { flex: 1; min-width: 300px; }
        .task-header { color: #4caf50; font-weight: bold; margin-bottom: 15px; border-bottom: 1px solid #333; padding-bottom: 5px; }
        .gpu-header { color: #ff9800; }
        
        .task-item { margin-bottom: 12px; font-size: 0.75em; cursor: pointer; padding: 8px; border-radius: 5px; transition: background 0.2s; }
        .task-item:hover { background: #1a1a1c; }
        .progress-bg { background: #222; height: 10px; border-radius: 5px; overflow: hidden; margin-top: 4px; position: relative; }
        .progress-fill { height: 100%; background: #4caf50; transition: width 0.5s; }
        .cpu-fill { background: linear-gradient(90deg, #4CAF50, #45a049); }
        .gpu-fill { background: linear-gradient(90deg, #ff9800, #e68900); }
        .suspended-fill { background: linear-gradient(90deg, #f44336, #d32f2f); }
        .progress-time { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); font-size: 0.65em; color: #fff; text-shadow: 0 1px 2px rgba(0,0,0,0.8); font-weight: 500; white-space: nowrap; pointer-events: none; }
        .modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); }
        .modal-content { background: #161618; margin: 5% auto; padding: 20px; border: 1px solid #333; border-radius: 10px; width: 90%; max-width: 600px; max-height: 80vh; overflow-y: auto; }
        .modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 1px solid #333; padding-bottom: 10px; }
        .close { color: #aaa; font-size: 28px; font-weight: bold; cursor: pointer; }
        .close:hover { color: #fff; }
        .modal-detail { margin: 10px 0; }
        .modal-detail label { color: #888; font-size: 0.9em; display: block; margin-bottom: 5px; }
        .modal-detail span { color: #e0e0e0; }
    </style>
</head>
<body>
    <div class="nav">
        <b>MISSION CONTROL v7.0</b>
        <a href="/admin" style="color:#4caf50; text-decoration:none; font-weight:bold;">ADMIN PANEL</a>
    </div>
    <div class="grid">
        <div class="card"><small>RAC</small><b id="rac">-</b></div>
        <div class="card"><small>CPU Temp</small><b id="cpu_temp">-</b></div>
        <div class="card gpu"><small>GPU Temp</small><b id="gpu_temp">-</b></div>
        <div class="card"><small>Power</small><b id="power">-</b></div>
        <div class="card"><small>Daily Cost</small><b id="daily_cost">-</b></div>
        <div class="card"><small>Jobs (C|G)</small><b><span id="cpu_jobs">0</span>|<span id="gpu_jobs">0</span></b></div>
        <div class="card"><small>Completed (Pending Upload)</small><b id="completed_ready">0</b></div>
        <div class="card"><small>Total Memory (Tasks)</small><b id="total_memory">0 MB</b></div>
        <div class="card"><small>RAC per Watt</small><b id="rac_per_watt">-</b></div>
        <div class="card"><small>Active Projects</small><b id="active_projects_count">0</b></div>
        <div class="card"><small>Tasks Completed Today</small><b id="tasks_completed_today">0</b></div>
        <div class="card"><small>Queued Tasks</small><b id="queued_tasks_count">0</b></div>
        <div class="card"><small>Disk Usage (BOINC)</small><b id="disk_usage_gb">0 GB</b></div>
        <div class="card"><small>CPU Utilization</small><b id="cpu_util_pct">0%</b></div>
        <div class="card gpu"><small>GPU Utilization</small><b id="gpu_util_pct">0%</b></div>
        <div class="card"><small>Load Average</small><b id="load_avg">0.00</b></div>
        <div class="card"><small>Total Credits</small><b id="total_credits">0</b></div>
        <div class="card"><small>Running vs Suspended</small><b id="running_vs_suspended">-</b></div>
        <div class="card"><small>BOINC Uptime</small><b id="boinc_uptime">N/A</b></div>
        <div class="card"><small>Failed Tasks</small><b id="failed_tasks_count">0</b></div>
        <div class="card"><small>Avg Task Duration</small><b id="avg_task_duration">N/A</b></div>
        <div class="card"><small>Time Until All Complete</small><b id="time_until_all_complete">N/A</b></div>
        <div class="card"><small>Cost per Credit</small><b id="cost_per_credit">-</b></div>
        <div class="card"><small>Network Status</small><b id="network_status">-</b></div>
    </div>

    <div class="charts-container">
            <div class="chart-wrapper"><div class="chart-box"><canvas id="tempChart"></canvas></div></div>
            <div class="chart-wrapper"><div class="chart-box"><canvas id="powerChart"></canvas></div></div>
        </div>

    <div class="task-container">
        <div class="task-column">
            <div class="task-header">GPU WORKLOAD</div>
            <div id="gpu_tasks"></div>
        </div>
        <div class="task-column">
            <div class="task-header">CPU WORKLOAD</div>
            <div id="cpu_tasks"></div>
        </div>
    </div>

    <script>
        const tempCtx = document.getElementById('tempChart').getContext('2d');
        const tempChart = new Chart(tempCtx, {
            type: 'line', 
            data: { 
                labels: [], 
                datasets: [
                    {label:'CPU °C', data:[], borderColor:'#2196f3', tension:0.3},
                    {label:'GPU °C', data:[], borderColor:'#ff9800', tension:0.3}
                ] 
            },
            options: { 
                responsive: true, 
                maintainAspectRatio: false,
                plugins: { legend: { display: true } },
                scales: { y: { beginAtZero: false } }
            }
        });
        
        const powerCtx = document.getElementById('powerChart').getContext('2d');
        const powerChart = new Chart(powerCtx, {
            type: 'line', 
            data: { 
                labels: [], 
                datasets: [
                    {label:'Watts', data:[], borderColor:'#f44336', tension:0.3}
                ] 
            },
            options: { 
                responsive: true, 
                maintainAspectRatio: false,
                plugins: { legend: { display: true } },
                scales: { y: { beginAtZero: false } }
            }
        });

        function update() {
            fetch('/data').then(r=>r.json()).then(d=>{
                document.getElementById('rac').innerText = d.rac;
                document.getElementById('cpu_temp').innerText = d.cpu_temp;
                document.getElementById('gpu_temp').innerText = d.gpu_temp;
                document.getElementById('power').innerText = d.power;
                document.getElementById('daily_cost').innerText = d.daily_cost;
                document.getElementById('cpu_jobs').innerText = d.cpu_jobs;
                document.getElementById('gpu_jobs').innerText = d.gpu_jobs;
                document.getElementById('completed_ready').innerText = d.completed_ready || 0;
                const totalMemMB = d.total_memory_mb || 0;
                const totalMemGB = totalMemMB / 1024;
                document.getElementById('total_memory').innerText = totalMemMB >= 1024 ? `${totalMemGB.toFixed(2)} GB` : `${totalMemMB.toFixed(0)} MB`;
                // New metrics
                document.getElementById('rac_per_watt').innerText = d.rac_per_watt || '-';
                document.getElementById('active_projects_count').innerText = d.active_projects_count || 0;
                document.getElementById('tasks_completed_today').innerText = d.tasks_completed_today || 0;
                document.getElementById('queued_tasks_count').innerText = d.queued_tasks_count || 0;
                document.getElementById('disk_usage_gb').innerText = d.disk_usage_gb ? `${d.disk_usage_gb} GB` : '0 GB';
                document.getElementById('cpu_util_pct').innerText = d.cpu_util_pct ? `${d.cpu_util_pct}%` : '0%';
                document.getElementById('gpu_util_pct').innerText = d.gpu_util_pct ? `${d.gpu_util_pct}%` : '0%';
                document.getElementById('load_avg').innerText = d.load_avg || '0.00';
                document.getElementById('total_credits').innerText = d.total_credits || '0';
                document.getElementById('running_vs_suspended').innerText = d.running_vs_suspended_ratio ? `${d.running_tasks_count}/${d.suspended_tasks_count}` : '-';
                document.getElementById('boinc_uptime').innerText = d.boinc_uptime || 'N/A';
                document.getElementById('failed_tasks_count').innerText = d.failed_tasks_count || 0;
                document.getElementById('avg_task_duration').innerText = d.avg_task_duration || 'N/A';
                document.getElementById('time_until_all_complete').innerText = d.time_until_all_complete || 'N/A';
                document.getElementById('cost_per_credit').innerText = d.cost_per_credit || '-';
                document.getElementById('network_status').innerText = d.network_status || '-';
                
                let gH = ''; d.gpu_tasks.forEach((t, idx)=>{
                    const fillClass = t.is_suspended ? 'progress-fill suspended-fill' : 'progress-fill gpu-fill';
                    const timeText = t.estimated_remaining ? t.estimated_remaining : '';
                    // Store task index and use it to look up task data from the array
                    gH += `<div class="task-item task-item-clickable" data-task-index="${idx}"><span>${t.pct}% - ${t.name}</span><div class="progress-bg"><div class="${fillClass}" style="width:${t.pct}%"></div>${timeText ? `<span class="progress-time">${timeText}</span>` : ''}</div></div>`;
                });
                document.getElementById('gpu_tasks').innerHTML = gH;
                // Attach click handlers after DOM update - store task data in closure
                const gpuTasksData = d.gpu_tasks;
                document.querySelectorAll('#gpu_tasks .task-item-clickable').forEach(el => {
                    el.addEventListener('click', function() {
                        const taskIndex = parseInt(this.getAttribute('data-task-index'));
                        if (taskIndex >= 0 && taskIndex < gpuTasksData.length) {
                            showTaskDetail(gpuTasksData[taskIndex]);
                        }
                    });
                });

                let cH = ''; d.cpu_tasks.forEach((t, idx)=>{
                    const fillClass = t.is_suspended ? 'progress-fill suspended-fill' : 'progress-fill cpu-fill';
                    const timeText = t.estimated_remaining ? t.estimated_remaining : '';
                    // Store task index and use it to look up task data from the array
                    cH += `<div class="task-item task-item-clickable" data-task-index="${idx}"><span>${t.pct}% - ${t.name}</span><div class="progress-bg"><div class="${fillClass}" style="width:${t.pct}%"></div>${timeText ? `<span class="progress-time">${timeText}</span>` : ''}</div></div>`;
                });
                document.getElementById('cpu_tasks').innerHTML = cH;
                // Attach click handlers after DOM update - store task data in closure
                const cpuTasksData = d.cpu_tasks;
                document.querySelectorAll('#cpu_tasks .task-item-clickable').forEach(el => {
                    el.addEventListener('click', function() {
                        const taskIndex = parseInt(this.getAttribute('data-task-index'));
                        if (taskIndex >= 0 && taskIndex < cpuTasksData.length) {
                            showTaskDetail(cpuTasksData[taskIndex]);
                        }
                    });
                });
            });
            fetch('/api/history').then(r=>r.json()).then(d=>{
                tempChart.data.labels=d.labels; 
                tempChart.data.datasets[0].data=d.cpu; 
                tempChart.data.datasets[1].data=d.gpu_temp; 
                tempChart.update('none');
                powerChart.data.labels=d.labels; 
                powerChart.data.datasets[0].data=d.pwr; 
                powerChart.update('none');
            });
        }
        function showTaskDetail(task) {
            const modal = document.getElementById('taskModal');
            document.getElementById('taskModalContent').innerHTML = `
                <div class="modal-header">
                    <h2 style="margin:0; color:#4caf50;">Task Details</h2>
                    <span class="close" onclick="document.getElementById('taskModal').style.display='none'">&times;</span>
                </div>
                <div class="modal-detail">
                    <label>Task Name</label>
                    <span>${task.name_full || task.name}</span>
                </div>
                <div class="modal-detail">
                    <label>Progress</label>
                    <span>${task.pct}%</span>
                </div>
                ${task.project_url ? `<div class="modal-detail"><label>Project URL</label><span>${task.project_url}</span></div>` : ''}
                ${task.received_time ? `<div class="modal-detail"><label>Received</label><span>${task.received_time}</span></div>` : ''}
                ${task.report_deadline ? `<div class="modal-detail"><label>Report Deadline</label><span>${task.report_deadline}</span></div>` : ''}
                ${task.elapsed_time ? `<div class="modal-detail"><label>Elapsed CPU Time</label><span>${task.elapsed_time}</span></div>` : ''}
                ${task.gpu_time ? `<div class="modal-detail"><label>GPU Time</label><span>${task.gpu_time}</span></div>` : ''}
                ${task.estimated_remaining ? `<div class="modal-detail"><label>Estimated Remaining</label><span>${task.estimated_remaining}</span></div>` : ''}
                ${task.resources ? `<div class="modal-detail"><label>Resources</label><span>${task.resources}</span></div>` : ''}
                ${task.memory_usage ? `<div class="modal-detail"><label>Memory Usage</label><span>${task.memory_usage}</span></div>` : ''}
                <button class="btn" id="viewTaskLogsBtn" style="width:100%; margin-top:15px; background:#2196f3;">View Logs for this Task</button>
            `;
            modal.style.display = 'block';
            // Attach event listener to the button (escape data before using)
            const btn = document.getElementById('viewTaskLogsBtn');
            if (btn) {
                const taskName = (task.name_full || task.name).split('"').join('&quot;');
                const projectUrl = (task.project_url || '').split('"').join('&quot;');
                btn.setAttribute('data-task-name', taskName);
                btn.setAttribute('data-project-url', projectUrl);
                btn.onclick = function() {
                    viewTaskLogs(this.getAttribute('data-task-name'), this.getAttribute('data-project-url') || '');
                };
            }
        }
        let currentTaskName = '';
        let currentProjectUrl = '';
        
        function viewTaskLogs(taskName, projectUrl) {
            currentTaskName = taskName;
            currentProjectUrl = projectUrl || '';
            const modal = document.getElementById('taskLogModal');
            modal.style.display = 'block';
            refreshTaskLogs();
        }
        
        function refreshTaskLogs() {
            const logContent = document.getElementById('taskLogContent');
            if (!logContent || !currentTaskName) return;
            
            logContent.innerHTML = 'Loading logs...';
            
            const params = new URLSearchParams({
                task_name: currentTaskName,
                level: 'all'
            });
            if (currentProjectUrl) {
                params.append('project_url', currentProjectUrl);
            }
            
            fetch(`/api/logs/task?${params}`)
                .then(r => r.text())
                .then(text => {
                    if (text.trim()) {
                        // Escape HTML entities first, then convert newlines to <br>
                        const escaped = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                        logContent.innerHTML = escaped.replace(new RegExp(String.fromCharCode(10), 'g'), '<br>');
                        logContent.scrollTop = logContent.scrollHeight;
                    } else {
                        logContent.innerHTML = '<div style="color:#888; text-align:center; padding:20px;">No logs found for this task</div>';
                    }
                })
                .catch(e => {
                    logContent.innerHTML = `<div style="color:#f44336;">Error loading logs: ${e}</div>`;
                });
        }
        
        function closeTaskLogs() {
            document.getElementById('taskLogModal').style.display = 'none';
            currentTaskName = '';
            currentProjectUrl = '';
        }
        
        window.onclick = function(event) {
            const modal = document.getElementById('taskModal');
            const logModal = document.getElementById('taskLogModal');
            if (event.target == modal) {
                modal.style.display = 'none';
            }
            if (event.target == logModal) {
                logModal.style.display = 'none';
            }
        }
        setInterval(update, 5000); update();
    </script>
    <div id="taskModal" class="modal">
        <div class="modal-content">
            <div id="taskModalContent"></div>
        </div>
    </div>
    <div id="taskLogModal" class="modal">
        <div class="modal-content" style="max-width:900px;">
            <div class="modal-header">
                <h2 style="margin:0; color:#2196f3;">Task Logs</h2>
                <span class="close" onclick="closeTaskLogs()">&times;</span>
            </div>
            <div id="taskLogContent" style="background:#000; padding:15px; border-radius:5px; font-family:monospace; font-size:0.85em; max-height:60vh; overflow-y:auto; color:#aaa; white-space:pre-wrap; word-wrap:break-word;">Loading logs...</div>
            <div style="margin-top:10px; display:flex; gap:10px;">
                <button class="btn" onclick="refreshTaskLogs()" style="background:#4caf50;">Refresh</button>
                <button class="btn" onclick="closeTaskLogs()" style="background:#f44336;">Close</button>
            </div>
        </div>
    </div>
</body>
</html>
"""
