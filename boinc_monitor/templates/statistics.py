"""Statistics template"""
HTML_STATISTICS = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { background: #0a0a0b; color: #e0e0e0; font-family: sans-serif; margin: 0; padding-bottom: 50px; }
        .nav { background: #161618; padding: 15px; border-bottom: 1px solid #333; display: flex; justify-content: space-between; align-items: center; }
        .nav a { color: #4caf50; text-decoration: none; font-weight: bold; }
        .content { padding: 20px; max-width: 1200px; margin: auto; }
        .section { background: #161618; padding: 20px; border-radius: 8px; margin-bottom: 20px; border: 1px solid #333; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .stat-card { background: #1a1a1c; padding: 15px; border-radius: 8px; border-left: 3px solid #4caf50; }
        .stat-card h4 { margin: 0 0 10px 0; color: #888; font-size: 0.8em; text-transform: uppercase; }
        .stat-card b { font-size: 1.5em; display: block; color: #4caf50; }
        .chart-container { background: #161618; padding: 15px; border-radius: 8px; height: 300px; margin-bottom: 20px; }
        .period-tabs { display: flex; gap: 10px; margin-bottom: 20px; }
        .tab { padding: 10px 20px; background: #1a1a1c; border: 1px solid #333; border-radius: 5px; cursor: pointer; }
        .tab.active { background: #4caf50; border-color: #4caf50; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }
        th { color: #4caf50; font-weight: bold; }
    </style>
</head>
<body>
    <div class="nav">
        <a href="/">← DASHBOARD</a>
        <b>STATISTICS</b>
        <a href="/admin">ADMIN →</a>
    </div>
    <div class="content">
        <div class="section">
            <h2 style="margin-top:0; color:#4caf50;">Performance Statistics</h2>
            <div class="period-tabs">
                <div class="tab active" onclick="showPeriod('weekly')">Weekly</div>
                <div class="tab" onclick="showPeriod('monthly')">Monthly</div>
                <div class="tab" onclick="showPeriod('all_time')">All Time</div>
            </div>
            <div id="stats-container"></div>
        </div>
        <div class="section">
            <h3 style="margin-top:0; color:#4caf50;">Daily Trends (Last 7 Days)</h3>
            <div class="chart-container">
                <canvas id="trendChart"></canvas>
            </div>
        </div>
    </div>
    <script>
        let statsData = {};
        function loadStats() {
            fetch('/api/statistics').then(r=>r.json()).then(d=>{
                statsData = d;
                showPeriod('weekly');
                updateTrendChart();
            }).catch(e=>console.error(e));
        }
        function showPeriod(period) {
            document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
            event.target.classList.add('active');
            const data = statsData[period] || {};
            document.getElementById('stats-container').innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <h4>Records</h4>
                        <b>${data.count || 0}</b>
                    </div>
                    <div class="stat-card">
                        <h4>Avg RAC</h4>
                        <b>${data.avg_rac || 0}</b>
                    </div>
                    <div class="stat-card">
                        <h4>Avg CPU Temp</h4>
                        <b>${(data.avg_cpu_temp || 0).toFixed(1)}°C</b>
                    </div>
                    <div class="stat-card">
                        <h4>Avg GPU Temp</h4>
                        <b>${(data.avg_gpu_temp || 0).toFixed(1)}°C</b>
                    </div>
                    <div class="stat-card">
                        <h4>Avg Power</h4>
                        <b>${(data.avg_power || 0).toFixed(1)}W</b>
                    </div>
                    <div class="stat-card">
                        <h4>Avg Load</h4>
                        <b>${(data.avg_load || 0).toFixed(1)}</b>
                    </div>
                </div>
                ${period === 'all_time' ? `
                <table>
                    <tr><th>First Record</th><td>${data.first_record || 'N/A'}</td></tr>
                    <tr><th>Last Record</th><td>${data.last_record || 'N/A'}</td></tr>
                    <tr><th>Min RAC</th><td>${data.min_rac || 0}</td></tr>
                    <tr><th>Max RAC</th><td>${data.max_rac || 0}</td></tr>
                </table>
                ` : ''}
            `;
        }
        function updateTrendChart() {
            const trends = statsData.daily_trends || [];
            const ctx = document.getElementById('trendChart').getContext('2d');
            if (window.trendChart) window.trendChart.destroy();
            window.trendChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: trends.map(t=>t.date),
                    datasets: [
                        {label:'Avg RAC', data:trends.map(t=>t.avg_rac), borderColor:'#4caf50', tension:0.3},
                        {label:'Avg CPU Temp', data:trends.map(t=>t.avg_cpu_temp), borderColor:'#2196f3', tension:0.3},
                        {label:'Avg GPU Temp', data:trends.map(t=>t.avg_gpu_temp), borderColor:'#ff9800', tension:0.3},
                        {label:'Avg Power', data:trends.map(t=>t.avg_power), borderColor:'#f44336', yAxisID:'y1', tension:0.3}
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: { y: { beginAtZero: true }, y1: { position: 'right', beginAtZero: true } }
                }
            });
        }
        loadStats();
        
        // #region agent log
        try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:script-end',message:'First script block ended',data:{},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
        // #endregion
    </script>
</body>
</html>
"""
