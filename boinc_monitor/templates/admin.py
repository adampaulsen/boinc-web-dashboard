"""Admin template"""
HTML_ADMIN = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { background: #0a0a0b; color: #eee; font-family: sans-serif; padding: 0; margin: 0; }
        .nav { background: #161618; padding: 15px; border-bottom: 1px solid #333; display: flex; justify-content: space-between; align-items: center; }
        .content { padding: 20px; max-width: 900px; margin: auto; }
        .section { background: #161618; padding: 20px; border-radius: 10px; margin-bottom: 20px; border: 1px solid #333; }
        .row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        input[type=range] { width: 50%; }
        .btn { padding: 10px 15px; border: none; border-radius: 5px; cursor: pointer; background: #4caf50; color: white; margin: 0 5px 5px 0; font-weight: bold; font-size: 0.8em; }
        .btn-red { background: #f44336; }
        .btn-blue { background: #2196f3; }
        #logBox { height: 250px; overflow-y: auto; background: #000; padding: 10px; font-size: 0.8em; color: #aaa; border: 1px solid #333; margin-top: 10px; font-family: monospace; white-space: pre-wrap; }
        input[type=number], input[type=text] { background: #000; color: #fff; border: 1px solid #444; padding: 8px; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="nav">
        <a href="/">← DASHBOARD</a>
        <div>
            <a href="/statistics" style="margin-right:15px;">STATISTICS</a>
            <b>ADMIN</b>
        </div>
    </div>
    <div class="content">
        <div class="section">
            <h3 style="margin-top:0; color:#4caf50;">1. Engine Configuration</h3>
            <div class="row"><label>CPU Allocation (%)</label><input type="range" id="cpu_limit" min="1" max="100" value="{{cpu_limit}}" oninput="this.nextElementSibling.innerText=this.value"><b>{{cpu_limit}}</b></div>
            <div class="row"><label>Work Buffer (Days)</label><input type="range" id="buffer" min="0.1" max="10" step="0.1" value="{{buffer}}" oninput="this.nextElementSibling.innerText=this.value"><b>{{buffer}}</b></div>
            <div class="row"><label>RAM Max (MB)</label><input type="number" id="ram_limit" value="{{ram_limit}}"></div>
            <div class="row"><label>Price per kWh ($)</label><input type="number" id="kwh_price" step="0.0001" value="{{kwh_price}}"></div>
            <div class="row"><label>Enable GPU (WX 9100)</label><input type="checkbox" id="use_gpu" {% if use_gpu %}checked{% endif %}></div>
            <button class="btn btn-blue" style="width:100%; margin-top:10px;" onclick="saveSettings()">SAVE ENGINE SETTINGS</button>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#9c27b0;">1.5. Application CPU Configuration</h3>
            <p style="color:#888; font-size:0.9em; margin-bottom:15px;">Configure CPU cores per application. Note: Only works if the application supports multi-threading. Most Einstein@Home applications are single-threaded.</p>
            {% if applications %}
                {% for app in applications %}
                <div class="row" style="margin-bottom:10px;">
                    <label style="flex:1; font-size:0.9em; word-break:break-all;">{{app}}</label>
                    <input type="number" id="app_{{loop.index0}}" min="1" max="128" value="{{app_config.get(app, '1')}}" style="width:80px; margin-left:10px;">
                    <span style="margin-left:5px; color:#888;">CPU(s)</span>
                </div>
                {% endfor %}
                <button class="btn" style="width:100%; margin-top:10px; background:#9c27b0;" onclick="saveAppConfig()">SAVE APPLICATION CPU SETTINGS</button>
            {% else %}
                <p style="color:#888; font-style:italic;">No applications detected. Start some tasks first.</p>
            {% endif %}
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#ff9800;">2. Project Operations</h3>
            {% for n, u, rs, uc, hc, susp in projects %}
            <div style="background:#222; padding:10px; border-radius:5px; margin-bottom:10px;">
                <b style="display:block; margin-bottom:8px;">{{n}}</b>
                <button class="btn project-btn" data-url="{{u|e}}" data-action="update">Update</button>
                <button class="btn project-btn" data-url="{{u|e}}" data-action="resume">Resume</button>
                <button class="btn btn-red project-btn" data-url="{{u|e}}" data-action="suspend">Suspend</button>
                <button class="btn btn-red project-btn" data-url="{{u|e}}" data-action="detach">Detach</button>
            </div>
            {% endfor %}
            <hr style="border:0; border-top:1px solid #333; margin:20px 0;">
            <div class="row">
                <input id="pUrl" placeholder="Project URL" style="flex:2; margin-right:5px;">
                <input id="pKey" placeholder="Account Key" style="flex:1; margin-right:5px;">
                <button class="btn" onclick="attach()">Attach</button>
            </div>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#ff5722;">3. Alert Configuration</h3>
            <div class="row"><label>GPU Temperature Threshold (°C)</label><input type="number" id="gpu_temp_threshold" min="0" max="150" step="0.1" value="{{gpu_temp_threshold}}"></div>
            <div class="row"><label>CPU Temperature Threshold (°C)</label><input type="number" id="cpu_temp_threshold" min="0" max="150" step="0.1" value="{{cpu_temp_threshold}}"></div>
            <div class="row"><label>RAC Floor</label><input type="number" id="rac_floor" min="0" max="10000" step="1" value="{{rac_floor}}"></div>
            <div class="row"><label>Enable Discord Alerts</label><input type="checkbox" id="discord_enabled" {% if discord_enabled %}checked{% endif %}></div>
            <div class="row"><label>Discord Webhook URL</label><input type="text" id="discord_webhook" value="{{discord_webhook}}" style="flex:1; min-width:300px;" placeholder="https://discord.com/api/webhooks/..."></div>
            <button class="btn" style="width:48%; margin-top:5px; background:#9c27b0;" onclick="testDiscordWebhook()">TEST WEBHOOK</button>
            <button class="btn btn-blue" style="width:48%; margin-top:5px; margin-left:4%;" onclick="saveAlertSettings()">SAVE ALERT SETTINGS</button>
            <small style="color:#888; display:block; margin-top:5px;">Note: boinc-alerts.service will restart automatically when settings are saved</small>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#00bcd4;">3.5. Service Management</h3>
            <div id="services_status" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:15px; margin-bottom:20px;">
                <div id="service_boinc-client" style="background:#222; padding:15px; border-radius:8px; border:1px solid #333;">
                    <div style="font-weight:bold; margin-bottom:8px;">BOINC Client</div>
                    <div class="service-status" id="status_boinc-client" style="color:#888; font-size:0.9em; margin-bottom:10px;">Loading...</div>
                    <div style="display:flex; gap:5px; flex-wrap:wrap; margin-bottom:8px;">
                        <button onclick="controlService('boinc-client', 'start')" class="btn" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Start</button>
                        <button onclick="controlService('boinc-client', 'stop')" class="btn btn-red" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Stop</button>
                        <button onclick="controlService('boinc-client', 'restart')" class="btn btn-blue" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Restart</button>
                    </div>
                    <button onclick="showServiceLogs('boinc-client')" style="width:100%; background:transparent; color:#4caf50; border:1px solid #4caf50; padding:6px; border-radius:4px; cursor:pointer; font-size:0.8em;">View Logs</button>
                </div>
                <div id="service_boinc-web" style="background:#222; padding:15px; border-radius:8px; border:1px solid #333;">
                    <div style="font-weight:bold; margin-bottom:8px;">Web Dashboard</div>
                    <div class="service-status" id="status_boinc-web" style="color:#888; font-size:0.9em; margin-bottom:10px;">Loading...</div>
                    <div style="display:flex; gap:5px; flex-wrap:wrap; margin-bottom:8px;">
                        <button onclick="controlService('boinc-web', 'start')" class="btn" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Start</button>
                        <button onclick="controlService('boinc-web', 'stop')" class="btn btn-red" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Stop</button>
                        <button onclick="controlService('boinc-web', 'restart')" class="btn btn-blue" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Restart</button>
                    </div>
                    <button onclick="showServiceLogs('boinc-web')" style="width:100%; background:transparent; color:#4caf50; border:1px solid #4caf50; padding:6px; border-radius:4px; cursor:pointer; font-size:0.8em;">View Logs</button>
                </div>
                <div id="service_boinc-logger" style="background:#222; padding:15px; border-radius:8px; border:1px solid #333;">
                    <div style="font-weight:bold; margin-bottom:8px;">Logger</div>
                    <div class="service-status" id="status_boinc-logger" style="color:#888; font-size:0.9em; margin-bottom:10px;">Loading...</div>
                    <div style="display:flex; gap:5px; flex-wrap:wrap; margin-bottom:8px;">
                        <button onclick="controlService('boinc-logger', 'start')" class="btn" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Start</button>
                        <button onclick="controlService('boinc-logger', 'stop')" class="btn btn-red" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Stop</button>
                        <button onclick="controlService('boinc-logger', 'restart')" class="btn btn-blue" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Restart</button>
                    </div>
                    <button onclick="showServiceLogs('boinc-logger')" style="width:100%; background:transparent; color:#4caf50; border:1px solid #4caf50; padding:6px; border-radius:4px; cursor:pointer; font-size:0.8em;">View Logs</button>
                </div>
                <div id="service_boinc-alerts" style="background:#222; padding:15px; border-radius:8px; border:1px solid #333;">
                    <div style="font-weight:bold; margin-bottom:8px;">Alerts</div>
                    <div class="service-status" id="status_boinc-alerts" style="color:#888; font-size:0.9em; margin-bottom:10px;">Loading...</div>
                    <div style="display:flex; gap:5px; flex-wrap:wrap; margin-bottom:8px;">
                        <button onclick="controlService('boinc-alerts', 'start')" class="btn" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Start</button>
                        <button onclick="controlService('boinc-alerts', 'stop')" class="btn btn-red" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Stop</button>
                        <button onclick="controlService('boinc-alerts', 'restart')" class="btn btn-blue" style="flex:1; min-width:60px; font-size:0.75em; padding:6px;">Restart</button>
                    </div>
                    <button onclick="showServiceLogs('boinc-alerts')" style="width:100%; background:transparent; color:#4caf50; border:1px solid #4caf50; padding:6px; border-radius:4px; cursor:pointer; font-size:0.8em;">View Logs</button>
                </div>
            </div>
            <div id="service_logs_modal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.8); z-index:1000; padding:20px; overflow:auto;">
                <div style="background:#161618; padding:20px; border-radius:10px; max-width:1200px; margin:auto; border:1px solid #333;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:15px; border-bottom:1px solid #333; padding-bottom:10px;">
                        <h3 id="service_logs_title" style="margin:0; color:#4caf50;">Service Logs</h3>
                        <button onclick="closeServiceLogs()" style="background:#f44336; color:#fff; border:none; padding:8px 15px; border-radius:5px; cursor:pointer; font-weight:bold;">Close</button>
                    </div>
                    <pre id="service_logs_content" style="background:#0a0a0b; padding:15px; border-radius:5px; overflow-x:auto; font-family:monospace; font-size:0.85em; max-height:70vh; overflow-y:auto; color:#aaa; border:1px solid #333; white-space:pre-wrap; word-wrap:break-word;"></pre>
                </div>
            </div>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#2196f3;">4. Maintenance & Logs</h3>
            <div style="margin-bottom:15px;">
                <button class="btn" onclick="doOp('','cleanup')" style="margin-right:10px;">Purge BOINC Notices</button>
                <button class="btn" onclick="exportLogs()" style="background:#4caf50;">Export Logs</button>
            </div>
            <div style="margin-bottom:15px; display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
                <label style="color:#888; margin-right:5px;">Filter:</label>
                <select id="logLevel" onchange="fetchLogs()" style="background:#000; color:#fff; border:1px solid #444; padding:6px; border-radius:4px; margin-right:10px;">
                    <option value="all">All Levels</option>
                    <option value="ERROR">Error</option>
                    <option value="WARNING">Warning</option>
                    <option value="INFO">Info</option>
                    <option value="DEBUG">Debug</option>
                </select>
                <input type="text" id="logSearch" placeholder="Search logs..." onkeyup="fetchLogs()" style="background:#000; color:#fff; border:1px solid #444; padding:6px; border-radius:4px; flex:1; min-width:200px; max-width:300px;">
                <label style="color:#888; display:flex; align-items:center; gap:5px;">
                    <input type="checkbox" id="logAutoRefresh" onchange="toggleLogAutoRefresh()" style="margin:0;">
                    <span>Auto-refresh (5s)</span>
                </label>
            </div>
            <div id="logBox" style="height:400px; overflow-y:auto; background:#000; padding:15px; font-size:0.85em; color:#aaa; border:1px solid #333; font-family:monospace; white-space:pre-wrap; word-wrap:break-word;">Loading logs...</div>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#9c27b0;">4.5. Backup & Restore</h3>
            <p style="color:#888; font-size:0.9em; margin-bottom:15px;">Backup and restore BOINC configuration files. Backups include all configuration files and settings.</p>
            <div style="margin-bottom:15px;">
                <div id="backupInfo" style="background:#222; padding:15px; border-radius:5px; margin-bottom:15px; font-size:0.9em;">
                    <div style="color:#888;">Checking for backups...</div>
                </div>
                <div style="display:flex; gap:10px; flex-wrap:wrap;">
                    <button class="btn" onclick="createBackup()" style="background:#4caf50;">Create Backup</button>
                    <button class="btn" onclick="restoreBackup()" style="background:#2196f3;">Restore from Backup</button>
                    <button class="btn" onclick="downloadBackup()" style="background:#ff9800;">Download Latest Backup</button>
                    <button class="btn btn-red" onclick="deleteBackup()" style="background:#f44336;">Delete Backup</button>
                </div>
            </div>
            <small style="color:#888; display:block; margin-top:10px;">Backups are stored in /var/lib/boinc/backups/. Restoring will restart BOINC services.</small>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#e91e63;">5. Task Management</h3>
            <div style="margin-bottom:15px;">
                <label style="color:#888; margin-right:10px;">Filter:</label>
                <select id="taskFilter" onchange="refreshTasks()" style="background:#000; color:#fff; border:1px solid #444; padding:6px; border-radius:4px; margin-right:10px;">
                    <option value="all">All Tasks</option>
                    <option value="executing">Executing</option>
                    <option value="suspended">Suspended</option>
                    <option value="downloaded">Downloaded</option>
                    <option value="uploaded">Uploaded</option>
                    <option value="aborted">Aborted</option>
                    <option value="failed">Failed</option>
                    <option value="ready_to_report">Ready to Report</option>
                </select>
                <button class="btn" onclick="refreshTasks()" style="background:#2196f3;">Refresh</button>
            </div>
            <div id="tasksList" style="background:#0a0a0b; padding:15px; border-radius:5px; border:1px solid #333; max-height:400px; overflow-y:auto; font-size:0.85em;">
                <div style="color:#888; text-align:center;">Loading tasks...</div>
            </div>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#9c27b0;">6. Network & Scheduling Settings</h3>
            <div class="row"><label>Max Upload Speed (bytes/sec)</label><input type="number" id="max_bytes_sec_up" min="0" value="{{max_bytes_sec_up|default('0', true)}}" style="flex:1; max-width:200px;"></div>
            <div class="row"><label>Max Download Speed (bytes/sec)</label><input type="number" id="max_bytes_sec_down" min="0" value="{{max_bytes_sec_down|default('0', true)}}" style="flex:1; max-width:200px;"></div>
            <div class="row"><label>CPU Scheduling Period (minutes)</label><input type="number" id="cpu_scheduling_period_minutes" min="1" max="1440" value="{{cpu_scheduling_period_minutes|default('60', true)}}" style="flex:1; max-width:200px;"></div>
            <small style="color:#888; display:block; margin-top:10px;">Note: Set to 0 for unlimited. CPU scheduling period controls how often BOINC re-evaluates CPU usage.</small>
            <button class="btn btn-blue" style="width:100%; margin-top:10px;" onclick="saveNetworkSettings()">SAVE NETWORK SETTINGS</button>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#00bcd4;">7. Database Management</h3>
            <div id="databaseInfo" style="background:#222; padding:15px; border-radius:5px; margin-bottom:15px; font-size:0.9em;">
                <div style="color:#888;">Loading database information...</div>
            </div>
            <div style="display:flex; gap:10px; flex-wrap:wrap;">
                <button class="btn" onclick="cleanupDatabase()" style="background:#ff9800;">Cleanup Old Data</button>
                <button class="btn" onclick="exportDatabase()" style="background:#4caf50;">Export Data (JSON)</button>
                <button class="btn" onclick="window.location.href='/api/export/csv'" style="background:#2196f3;">Export Data (CSV)</button>
            </div>
            <small style="color:#888; display:block; margin-top:10px;">Cleanup removes historical data older than the specified number of days. Export downloads all historical data.</small>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#ff5722;">8. Dashboard Customization</h3>
            <div class="row"><label>Refresh Interval (seconds)</label><input type="number" id="refreshInterval" min="5" max="300" value="10" style="flex:1; max-width:100px;"></div>
            <div style="margin-top:15px;">
                <label style="color:#888; font-size:0.9em; display:block; margin-bottom:10px;">Visible Metrics (toggle to show/hide on dashboard):</label>
                <div id="metricToggles" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:10px;">
                    <!-- Toggles will be populated by JavaScript -->
                </div>
            </div>
            <button class="btn btn-blue" style="width:100%; margin-top:10px;" onclick="saveDashboardPreferences()">SAVE DASHBOARD PREFERENCES</button>
            <small style="color:#888; display:block; margin-top:10px;">Preferences are stored in your browser and persist across sessions.</small>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#795548;">9. Advanced Configuration</h3>
            <p style="color:#888; font-size:0.9em; margin-bottom:15px;">View and edit BOINC configuration files. Changes take effect after BOINC client restart.</p>
            <div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:15px;">
                <button class="btn" onclick="viewAdvancedConfig()" style="background:#795548;">View Configuration Files</button>
            </div>
            <small style="color:#888; display:block;">This opens a new window showing the contents of global_prefs_override.xml, cc_config.xml, and app_config.xml.</small>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#f44336;">10. Security Settings</h3>
            <form onsubmit="event.preventDefault(); changePassword(); return false;">
                <div class="row"><label>New Password</label><input type="password" id="newPassword" autocomplete="new-password" style="flex:1; max-width:300px;" placeholder="Enter new password" required></div>
                <div class="row"><label>Confirm Password</label><input type="password" id="confirmPassword" autocomplete="new-password" style="flex:1; max-width:300px;" placeholder="Confirm new password" required></div>
                <button type="submit" class="btn btn-red" style="width:100%; margin-top:10px;">CHANGE ADMIN PASSWORD</button>
            </form>
            <small style="color:#888; display:block; margin-top:10px;">Password must be at least 6 characters. You will need to re-authenticate after changing the password.</small>
        </div>

        <div class="section">
            <h3 style="margin-top:0; color:#607d8b;">11. Automation & Triggers</h3>
            <p style="color:#888; font-size:0.9em; margin-bottom:15px; font-style:italic;">This section is reserved for future automation features such as:</p>
            <ul style="color:#888; font-size:0.9em; margin-left:20px; line-height:1.8;">
                <li>Scheduled task suspension/resumption</li>
                <li>Automatic project switching based on conditions</li>
                <li>Power management triggers</li>
                <li>Custom alert rules and actions</li>
                <li>Workflow automation</li>
            </ul>
            <p style="color:#888; font-size:0.85em; margin-top:15px; font-style:italic;">Coming soon...</p>
        </div>
    </div>

    <script>
        // #region agent log
        try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:admin-script-start',message:'Admin script block started',data:{},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
        // #endregion
        function saveSettings() {
            const data = {
                cpu_limit: document.getElementById('cpu_limit').value,
                buffer: document.getElementById('buffer').value,
                ram_limit: document.getElementById('ram_limit').value,
                kwh_price: document.getElementById('kwh_price').value,
                use_gpu: document.getElementById('use_gpu').checked,
                disk_limit: 100
            };
            fetch('/api/save_settings', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)}).then(r=>r.json()).then(d=>alert(d.status));
        }
        function saveAppConfig() {
            const apps = {{applications|tojson}};
            const appConfig = {};
            apps.forEach((app, idx) => {
                const input = document.getElementById('app_' + idx);
                if (input && input.value) {
                    appConfig[app] = parseInt(input.value) || 1;
                }
            });
            fetch('/api/save_app_config', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({app_config: appConfig})})
                .then(r=>r.json())
                .then(d=>{
                    if (d.status === 'Success') {
                        alert('Application CPU settings saved! BOINC client will be restarted.');
                    } else {
                        alert('Error: ' + (d.error || 'Unknown error'));
                    }
                })
                .catch(e=>alert('Error saving settings: ' + e));
        }
        function testDiscordWebhook() {
            const webhookUrl = document.getElementById('discord_webhook').value.trim();
            if (!webhookUrl) {
                alert('Please enter a webhook URL first');
                return;
            }
            const btn = event.target;
            const originalText = btn.innerText;
            btn.disabled = true;
            btn.innerText = 'Testing...';
            fetch('/api/test_discord_webhook', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({webhook_url: webhookUrl})})
                .then(r=>r.json())
                .then(d=>{
                    if(d.error) {
                        alert('Test Failed: ' + d.error);
                    } else {
                        alert('✅ ' + (d.message || d.status));
                    }
                })
                .catch(e=>alert('Error: ' + e))
                .finally(()=>{
                    btn.disabled = false;
                    btn.innerText = originalText;
                });
        }
        function changePassword() {
            const newPassword = document.getElementById('newPassword').value;
            const confirmPassword = document.getElementById('confirmPassword').value;
            
            if (!newPassword) {
                alert('Please enter a new password');
                return;
            }
            
            if (newPassword !== confirmPassword) {
                alert('Passwords do not match');
                return;
            }
            
            if (newPassword.length < 6) {
                alert('Password must be at least 6 characters');
                return;
            }
            
            if (!confirm('Are you sure you want to change the password? You will need to re-authenticate.')) {
                return;
            }
            
            fetch('/api/security/change_password', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({password: newPassword})
            })
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        alert('Error: ' + data.error);
                    } else {
                        alert('✅ ' + (data.message || 'Password changed successfully'));
                        document.getElementById('newPassword').value = '';
                        document.getElementById('confirmPassword').value = '';
                        // Note: User will need to re-authenticate on next request
                    }
                })
                .catch(e => alert('Error: ' + e));
        }

        function loadDashboardPreferences() {
            const savedInterval = localStorage.getItem('boinc_refresh_interval');
            if (savedInterval) {
                const intervalInput = document.getElementById('refreshInterval');
                if (intervalInput) {
                    intervalInput.value = savedInterval;
                }
            }
        }
        
        function saveDashboardPreferences() {
            const refreshInterval = parseInt(document.getElementById('refreshInterval').value);
            if (refreshInterval < 1 || refreshInterval > 300) {
                alert('Refresh interval must be between 1 and 300 seconds');
                return;
            }
            
            // Save to localStorage
            localStorage.setItem('boinc_refresh_interval', refreshInterval.toString());
            
            alert(`✅ Dashboard preferences saved! Refresh interval set to ${refreshInterval} seconds.\nNote: You may need to refresh the dashboard page for changes to take effect.`);
        }

        // Load saved preferences on DOM ready
        window.addEventListener('DOMContentLoaded', function() {
            loadDashboardPreferences();
        });

        function saveNetworkSettings() {
            const data = {
                max_bytes_sec_up: document.getElementById('max_bytes_sec_up').value,
                max_bytes_sec_down: document.getElementById('max_bytes_sec_down').value,
                cpu_scheduling_period: document.getElementById('cpu_scheduling_period').value
            };
            const btn = event.target;
            const originalText = btn.innerText;
            btn.disabled = true;
            btn.innerText = 'Saving...';
            fetch('/api/save_network_settings', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})
                .then(r=>r.json())
                .then(d=>{
                    if(d.error) {
                        alert('Error: ' + d.error);
                    } else {
                        alert(d.message || d.status);
                    }
                })
                .catch(e=>alert('Error: ' + e))
                .finally(()=>{
                    btn.disabled = false;
                    btn.innerText = originalText;
                });
        }
        function saveAlertSettings() {
            const data = {
                gpu_temp_threshold: document.getElementById('gpu_temp_threshold').value,
                cpu_temp_threshold: document.getElementById('cpu_temp_threshold').value,
                rac_floor: document.getElementById('rac_floor').value,
                discord_enabled: document.getElementById('discord_enabled').checked,
                discord_webhook: document.getElementById('discord_webhook').value
            };
            const btn = event.target;
            const originalText = btn.innerText;
            btn.disabled = true;
            btn.innerText = 'Saving...';
            fetch('/api/save_alert_settings', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})
                .then(r=>r.json())
                .then(d=>{
                    if(d.error) {
                        alert('Error: ' + d.error);
                    } else {
                        alert(d.message || d.status);
                    }
                })
                .catch(e=>alert('Error: ' + e))
                .finally(()=>{
                    btn.disabled = false;
                    btn.innerText = originalText;
                });
        }
        function doOp(u, a){ fetch('/api/control', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({url:u, action:a})}).then(()=>alert('Sent')); }
        function attach(){
            const url = document.getElementById('pUrl').value.trim();
            const key = document.getElementById('pKey').value.trim();
            
            if (!url) {
                alert('Please enter a project URL');
                return;
            }
            
            if (!key) {
                alert('Please enter an account key');
                return;
            }
            
            fetch('/api/control', {
                method:'POST', 
                headers:{'Content-Type':'application/json'}, 
                body:JSON.stringify({action:'attach', url:url, key:key})
            })
            .then(r => r.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert('✅ Project attachment initiated successfully!');
                    document.getElementById('pUrl').value = '';
                    document.getElementById('pKey').value = '';
                    // Reload page after a short delay to show the new project
                    setTimeout(() => window.location.reload(), 1500);
                }
            })
            .catch(e => {
                alert('Network error: ' + e.message);
            });
        }
        
        // Project button event handlers (using event delegation for robustness)
        // This works even if buttons are added dynamically
        document.addEventListener('click', function(e) {
            if (e.target && e.target.classList.contains('project-btn')) {
                const url = e.target.getAttribute('data-url');
                const action = e.target.getAttribute('data-action');
                if (url && action) {
                    doOp(url, action);
                }
            }
            // Task button handlers (also using event delegation)
            if (e.target && e.target.classList.contains('task-btn')) {
                const url = e.target.getAttribute('data-url');
                const name = e.target.getAttribute('data-name');
                const action = e.target.getAttribute('data-action');
                if (url && name && action) {
                    controlTask(url, name, action);
                }
            }
        });
        
        let logAutoRefreshInterval = null;
        
        function fetchLogs() {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:fetchLogs:entry',message:'fetchLogs called',data:{timestamp:Date.now()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            const logBox = document.getElementById('logBox');
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:fetchLogs:check',message:'Checking logBox element',data:{logBoxFound:!!logBox},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (!logBox) return;
            
            const level = document.getElementById('logLevel') ? document.getElementById('logLevel').value : 'all';
            const search = document.getElementById('logSearch') ? document.getElementById('logSearch').value.toLowerCase() : '';
            
            fetch(`/api/logs?level=${level}&search=${encodeURIComponent(search)}`)
                .then(r => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:fetchLogs:response',message:'Logs API response',data:{status:r.status,ok:r.ok},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    return r.text();
                })
                .then(text => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:fetchLogs:success',message:'Logs fetched successfully',data:{textLength:text.length,hasContent:!!text.trim()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    if (text.trim()) {
                        // Apply search highlighting if search term exists
                        if (search) {
                            // Escape special regex characters - build pattern character by character to avoid issues
                            let escapedSearch = '';
                            const specialChars = ['.', '*', '+', '?', '^', '$', '(', ')', '[', ']', '|', '/', String.fromCharCode(92)];
                            for (let i = 0; i < search.length; i++) {
                                const char = search[i];
                                if (specialChars.indexOf(char) !== -1) {
                                    escapedSearch += String.fromCharCode(92) + char;
                                } else {
                                    escapedSearch += char;
                                }
                            }
                            const regex = new RegExp('(' + escapedSearch + ')', 'gi');
                            text = text.replace(regex, '<mark style="background:#ffeb3b; color:#000;">$1</mark>');
                        }
                        logBox.innerHTML = text;
                        // Auto-scroll to bottom
                        logBox.scrollTop = logBox.scrollHeight;
                    } else {
                        logBox.innerHTML = '<div style="color:#888; text-align:center; padding:20px;">No logs found</div>';
                    }
                })
                .catch(e => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:fetchLogs:error',message:'Error fetching logs',data:{error:e.toString()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'E'})}).catch(()=>{}); } catch(err) { console.error('Debug log error:', err); }
                    // #endregion
                    logBox.innerHTML = '<div style="color:#f44336;">Error loading logs: ' + e + '</div>';
                });
        }
        
        function toggleLogAutoRefresh() {
            const checkbox = document.getElementById('logAutoRefresh');
            if (!checkbox) return;
            
            if (checkbox.checked) {
                logAutoRefreshInterval = setInterval(fetchLogs, 5000);
            } else {
                if (logAutoRefreshInterval) {
                    clearInterval(logAutoRefreshInterval);
                    logAutoRefreshInterval = null;
                }
            }
        }
        
        function exportLogs() {
            const level = document.getElementById('logLevel') ? document.getElementById('logLevel').value : 'all';
            const search = document.getElementById('logSearch') ? document.getElementById('logSearch').value : '';
            window.location.href = `/api/logs/export?level=${level}&search=${encodeURIComponent(search)}`;
        }
        function exportJSON(){ fetch('/api/export/json').then(r=>r.json()).then(d=>{const blob=new Blob([JSON.stringify(d, null, 2)], {type:'application/json'}); const url=URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download='boinc_history.json'; a.click(); URL.revokeObjectURL(url); }).catch(e=>alert('Error: ' + e)); }

        // Service Management functions
        function updateServicesStatus() {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:entry',message:'updateServicesStatus called',data:{timestamp:Date.now()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            fetch('/api/services/status')
                .then(r => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:response',message:'API response received',data:{status:r.status,ok:r.ok},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    if (!r.ok) throw new Error('HTTP ' + r.status);
                    return r.json();
                })
                .then(data => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:data',message:'Processing data',data:{servicesCount:Object.keys(data).length,services:Object.keys(data)},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    for (const [service, status] of Object.entries(data)) {
                        // Try to find status element by ID first (more reliable)
                        const statusElem = document.getElementById('status_' + service);
                        // #region agent log
                        try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:loop',message:'Updating service status',data:{service:service,statusElemFound:!!statusElem,isActive:status.active},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                        // #endregion
                        if (statusElem) {
                            const isActive = status.active;
                            statusElem.innerHTML = isActive ? 
                                '<span style="color:#4caf50;">● Running</span>' : 
                                '<span style="color:#f44336;">● Stopped</span>';
                        } else {
                            // Fallback: find by class within service container
                            const serviceElem = document.getElementById('service_' + service);
                            if (serviceElem) {
                                const statusSpan = serviceElem.querySelector('.service-status');
                                if (statusSpan) {
                                    const isActive = status.active;
                                    statusSpan.innerHTML = isActive ? 
                                        '<span style="color:#4caf50;">● Running</span>' : 
                                        '<span style="color:#f44336;">● Stopped</span>';
                                } else {
                                    console.warn('Status element not found for service:', service);
                                    // #region agent log
                                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:notfound',message:'Status element not found',data:{service:service},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                                    // #endregion
                                }
                            } else {
                                console.warn('Service element not found:', 'service_' + service);
                                // #region agent log
                                try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:serviceNotFound',message:'Service element not found',data:{service:service,elementId:'service_'+service},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                                // #endregion
                            }
                        }
                    }
                })
                .catch(e => {
                    console.error('Error fetching service status:', e);
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateServicesStatus:error',message:'Error fetching service status',data:{error:e.toString()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{}); } catch(err) { console.error('Debug log error:', err); }
                    // #endregion
                    // Update all status elements to show error
                    document.querySelectorAll('.service-status').forEach(elem => {
                        elem.innerHTML = '<span style="color:#ff9800;">● Error</span>';
                    });
                });
        }

        function controlService(service, action) {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:controlService:entry',message:'controlService called',data:{service:service,action:action},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (!confirm(`Are you sure you want to ${action} ${service}?`)) return;
            fetch(`/api/services/${service}/${action}`, {method: 'POST'})
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        alert('Error: ' + data.error);
                    } else {
                        alert('✅ ' + (data.message || 'Success'));
                        setTimeout(updateServicesStatus, 1000);
                    }
                })
                .catch(e => alert('Error: ' + e));
        }

        function showServiceLogs(service) {
            // #region agent log
            fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:showServiceLogs:entry',message:'showServiceLogs called',data:{service:service},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
            // #endregion
            const modal = document.getElementById('service_logs_modal');
            const title = document.getElementById('service_logs_title');
            const content = document.getElementById('service_logs_content');
            
            title.textContent = service + ' Logs';
            content.textContent = 'Loading logs...';
            modal.style.display = 'block';
            
            fetch(`/api/services/${service}/logs?lines=200`)
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        content.textContent = 'Error: ' + data.error;
                    } else {
                        content.textContent = data.logs || 'No logs available';
                    }
                })
                .catch(e => {
                    content.textContent = 'Error loading logs: ' + e;
                });
        }

        function closeServiceLogs() {
            document.getElementById('service_logs_modal').style.display = 'none';
        }
        
        // Backup & Restore functions
        function updateBackupInfo() {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateBackupInfo:entry',message:'updateBackupInfo called',data:{timestamp:Date.now()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'F'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            const infoContainer = document.getElementById('backupInfo');
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateBackupInfo:check',message:'Checking backupInfo element',data:{infoContainerFound:!!infoContainer},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'F'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (!infoContainer) return;
            
            fetch('/api/backup/info')
                .then(r => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateBackupInfo:response',message:'Backup API response',data:{status:r.status,ok:r.ok},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'F'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    return r.json();
                })
                .then(data => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateBackupInfo:success',message:'Backup info fetched',data:{hasError:!!data.error,backupsCount:data.backups?data.backups.length:0},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'F'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    if (data.error) {
                        infoContainer.innerHTML = '<div style="color:#f44336;">Error: ' + data.error + '</div>';
                        return;
                    }
                    if (data.backups && data.backups.length > 0) {
                        const latest = data.backups[0];
                        // Escape HTML to prevent formatting issues
                        const backupName = latest.name.replace(/</g, '&lt;').replace(/>/g, '&gt;');
                        const createdDate = latest.created.replace(/</g, '&lt;').replace(/>/g, '&gt;');
                        infoContainer.innerHTML = 
                            '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:15px; align-items:start;">' +
                            '<div style="word-break:break-word;"><strong style="color:#888; display:block; margin-bottom:5px;">Latest Backup:</strong><span style="color:#4caf50; word-break:break-all;">' + backupName + '</span></div>' +
                            '<div><strong style="color:#888; display:block; margin-bottom:5px;">Created:</strong><span style="color:#4caf50;">' + createdDate + '</span></div>' +
                            '<div><strong style="color:#888; display:block; margin-bottom:5px;">Size:</strong><span style="color:#4caf50;">' + latest.size_mb + ' MB</span></div>' +
                            '<div><strong style="color:#888; display:block; margin-bottom:5px;">Total Backups:</strong><span style="color:#4caf50;">' + data.backups.length + '</span></div>' +
                            '</div>';
                    } else {
                        infoContainer.innerHTML = '<div style="color:#888; text-align:center; padding:20px;">No backups found. Create your first backup to get started.</div>';
                    }
                })
                .catch(e => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateBackupInfo:error',message:'Error fetching backup info',data:{error:e.toString()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'G'})}).catch(()=>{}); } catch(err) { console.error('Debug log error:', err); }
                    // #endregion
                    infoContainer.innerHTML = '<div style="color:#f44336;">Error loading backup info: ' + e + '</div>';
                });
        }
        
        function createBackup() {
            if (!confirm('Create a new backup of all BOINC configuration files?')) return;
            
            fetch('/api/backup/create', {method: 'POST'})
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        alert('Error: ' + data.error);
                    } else {
                        alert('✅ Backup created successfully!\\nFile: ' + data.backup_name);
                        updateBackupInfo();
                    }
                })
                .catch(e => alert('Error: ' + e));
        }
        
        function restoreBackup() {
            fetch('/api/backup/list')
                .then(r => r.json())
                .then(data => {
                    if (data.error || !data.backups || data.backups.length === 0) {
                        alert('No backups available to restore.');
                        return;
                    }
                    
                    const backupList = data.backups.map((b, i) => `${i + 1}. ${b.name} (${b.created}, ${b.size_mb} MB)`).join('\\n');
                    const choice = prompt(`Available backups:\\n\\n${backupList}\\n\\nEnter the number of the backup to restore (1-${data.backups.length}):`);
                    
                    if (!choice || isNaN(choice) || parseInt(choice) < 1 || parseInt(choice) > data.backups.length) {
                        return;
                    }
                    
                    const selectedBackup = data.backups[parseInt(choice) - 1];
                    if (!confirm(`Are you sure you want to restore backup "${selectedBackup.name}"?\\n\\nThis will replace all current BOINC configuration files and restart services.`)) {
                        return;
                    }
                    
                    fetch(`/api/backup/restore/${encodeURIComponent(selectedBackup.name)}`, {method: 'POST'})
                        .then(r => r.json())
                        .then(data => {
                            if (data.error) {
                                alert('Error: ' + data.error);
                            } else {
                                alert('✅ Backup restored successfully! Services will restart.');
                                setTimeout(() => location.reload(), 2000);
                            }
                        })
                        .catch(e => alert('Error: ' + e));
                })
                .catch(e => alert('Error loading backups: ' + e));
        }
        
        function downloadBackup() {
            fetch('/api/backup/list')
                .then(r => r.json())
                .then(data => {
                    if (data.error || !data.backups || data.backups.length === 0) {
                        alert('No backups available to download.');
                        return;
                    }
                    // Download the latest backup
                    window.location.href = `/api/backup/download/${encodeURIComponent(data.backups[0].name)}`;
                })
                .catch(e => alert('Error: ' + e));
        }
        
        function deleteBackup() {
            fetch('/api/backup/list')
                .then(r => r.json())
                .then(data => {
                    if (data.error || !data.backups || data.backups.length === 0) {
                        alert('No backups available to delete.');
                        return;
                    }
                    
                    const backupList = data.backups.map((b, i) => `${i + 1}. ${b.name} (${b.created})`).join('\\n');
                    const choice = prompt(`Available backups:\\n\\n${backupList}\\n\\nEnter the number of the backup to delete (1-${data.backups.length}):`);
                    
                    if (!choice || isNaN(choice) || parseInt(choice) < 1 || parseInt(choice) > data.backups.length) {
                        return;
                    }
                    
                    const selectedBackup = data.backups[parseInt(choice) - 1];
                    if (!confirm(`Are you sure you want to DELETE backup "${selectedBackup.name}"?\\n\\nThis cannot be undone!`)) {
                        return;
                    }
                    
                    fetch(`/api/backup/delete/${encodeURIComponent(selectedBackup.name)}`, {method: 'POST'})
                        .then(r => r.json())
                        .then(data => {
                            if (data.error) {
                                alert('Error: ' + data.error);
                            } else {
                                alert('✅ Backup deleted successfully!');
                                updateBackupInfo();
                            }
                        })
                        .catch(e => alert('Error: ' + e));
                })
                .catch(e => alert('Error loading backups: ' + e));
        }

        // Initialize on load
        // #region agent log
        try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:init:start',message:'Initialization started',data:{timestamp:Date.now()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'H'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
        // #endregion
        if (document.getElementById('metricToggles')) {
            loadDashboardPreferences();
        }
        if (document.getElementById('tasksList')) {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:init:tasksList',message:'Calling refreshTasks',data:{refreshTasksDefined:typeof refreshTasks!=='undefined'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'H'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (typeof refreshTasks === 'function') {
                refreshTasks();
            } else {
                console.error('refreshTasks is not defined');
            }
        }
        if (document.getElementById('databaseInfo')) {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:init:databaseInfo',message:'Calling updateDatabaseInfo',data:{updateDatabaseInfoDefined:typeof updateDatabaseInfo!=='undefined'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'H'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (typeof updateDatabaseInfo === 'function') {
                updateDatabaseInfo();
            } else {
                console.error('updateDatabaseInfo is not defined');
            }
        }
        if (document.getElementById('logBox')) {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:init:logBox',message:'Calling fetchLogs',data:{fetchLogsDefined:typeof fetchLogs!=='undefined'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'H'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (typeof fetchLogs === 'function') {
                fetchLogs();
            } else {
                console.error('fetchLogs is not defined');
            }
        }
        if (document.getElementById('backupInfo')) {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:init:backupInfo',message:'Calling updateBackupInfo',data:{updateBackupInfoDefined:typeof updateBackupInfo!=='undefined'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'H'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (typeof updateBackupInfo === 'function') {
                updateBackupInfo();
            } else {
                console.error('updateBackupInfo is not defined');
            }
        }
        
        // Update service status on load and periodically
        // #region agent log
        try {
            fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:init',message:'Script initialization check',data:{showServiceLogsDefined:typeof showServiceLogs!=='undefined',controlServiceDefined:typeof controlService!=='undefined',updateServicesStatusDefined:typeof updateServicesStatus!=='undefined'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
        } catch(e) {
            console.error('Debug log error:', e);
        }
        // #endregion
        updateServicesStatus();
        setInterval(updateServicesStatus, 5000);

        // Task Management functions
        function refreshTasks() {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:refreshTasks:entry',message:'refreshTasks called',data:{timestamp:Date.now()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'I'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            const filter = document.getElementById('taskFilter') ? document.getElementById('taskFilter').value : 'all';
            fetch('/api/tasks')
                .then(r => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:refreshTasks:response',message:'Tasks API response',data:{status:r.status,ok:r.ok},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'I'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    return r.json();
                })
                .then(data => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:refreshTasks:data',message:'Tasks data received',data:{hasError:!!data.error,tasksCount:data.tasks?data.tasks.length:0},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'I'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    const container = document.getElementById('tasksList');
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:refreshTasks:container',message:'Checking tasksList container',data:{containerFound:!!container},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'I'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    if (!container) return;
                    
                    if (data.error) {
                        container.innerHTML = '<div style="color:#f44336;">Error: ' + data.error + '</div>';
                        return;
                    }
                    
                    let tasks = data.tasks || [];
                    
                    // Filter tasks
                    if (filter !== 'all') {
                        if (filter === 'executing') {
                            tasks = tasks.filter(t => t.active_state === 'EXECUTING');
                        } else if (filter === 'suspended') {
                            tasks = tasks.filter(t => t.active_state === 'SUSPENDED');
                        } else {
                            tasks = tasks.filter(t => t.state === filter);
                        }
                    }
                    
                    if (tasks.length === 0) {
                        container.innerHTML = '<div style="color:#888; text-align:center; padding:20px;">No tasks found</div>';
                        return;
                    }
                    
                    // Group by state for better display
                    const stateColors = {
                        'executing': '#4caf50',
                        'suspended': '#ff9800',
                        'downloaded': '#2196f3',
                        'completed': '#9e9e9e',
                        'compute_error': '#f44336'
                    };
                    
                    let html = '';
                    for (const task of tasks.slice(0, 200)) { // Limit to 200 tasks
                        const state = task.active_state || task.state;
                        const color = stateColors[state.toLowerCase()] || stateColors[task.state] || '#888';
                        const name = task.name.length > 60 ? task.name.substring(0, 60) + '...' : task.name;
                        const projectName = task.project ? task.project.substring(task.project.lastIndexOf('/') + 1) : 'N/A';
                        // Escape single quotes in name for use in HTML attributes (using split/join to avoid regex in template literal)
                        const escapedName = name.split("'").join("&#39;");
                        const escapedProject = (task.project || '').split("'").join("&#39;");
                        
                        html += `<div style="background:#161618; padding:10px; border-radius:5px; margin-bottom:8px; border-left:3px solid ${color};">
                            <div style="display:flex; justify-content:space-between; align-items:start; flex-wrap:wrap;">
                                <div style="flex:1; min-width:200px;">
                                    <div style="color:#fff; font-weight:bold; margin-bottom:5px; word-break:break-word;">${name}</div>
                                    <div style="font-size:0.85em; color:#888;">
                                        State: <span style="color:${color};">${state}</span> | 
                                        Project: ${projectName}
                                        ${task.ready_to_report ? ' | Ready to Report' : ''}
                                    </div>
                                </div>
                                <div style="display:flex; gap:5px; margin-top:5px;">
                                    ${state === 'EXECUTING' ? `<button class="btn task-btn" data-url="${escapedProject}" data-task-name="${escapedName}" data-action="suspend" style="font-size:0.75em; padding:4px 8px;">Suspend</button>` : ''}
                                    ${state === 'SUSPENDED' ? `<button class="btn task-btn" data-url="${escapedProject}" data-task-name="${escapedName}" data-action="resume" style="font-size:0.75em; padding:4px 8px;">Resume</button>` : ''}
                                    <button class="btn btn-red task-btn" data-url="${escapedProject}" data-task-name="${escapedName}" data-action="abort" style="font-size:0.75em; padding:4px 8px;">Abort</button>
                                </div>
                            </div>
                        </div>`;
                    }
                    
                    container.innerHTML = html;
                })
                .catch(e => {
                    const container = document.getElementById('tasksList');
                    if (container) {
                        container.innerHTML = '<div style="color:#f44336;">Error loading tasks: ' + e + '</div>';
                    }
                });
        }

        function controlTask(url, taskName, action) {
            if (!confirm(`Are you sure you want to ${action} this task?`)) return;
            fetch(`/api/task/${encodeURIComponent(url)}/${encodeURIComponent(taskName)}/${action}`, {
                method: 'POST'
            })
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        alert('Error: ' + data.error);
                    } else {
                        alert('✅ ' + (data.message || 'Success'));
                        refreshTasks();
                    }
                })
                .catch(e => alert('Error: ' + e));
        }

        // Task Management - use event delegation for task buttons
        document.addEventListener('click', function(e) {
            if (e.target.classList.contains('task-btn')) {
                const url = e.target.getAttribute('data-url');
                const taskName = e.target.getAttribute('data-task-name');
                const action = e.target.getAttribute('data-action');
                if (url && taskName && action) {
                    controlTask(url, taskName, action);
                }
            }
        });
        
        // Initialize task list if section exists
        if (document.getElementById('taskFilter')) {
            document.getElementById('taskFilter').addEventListener('change', refreshTasks);
            refreshTasks();
        }

        // Database Management functions
        function updateDatabaseInfo() {
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateDatabaseInfo:entry',message:'updateDatabaseInfo called',data:{timestamp:Date.now()},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'J'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            const infoContainer = document.getElementById('databaseInfo');
            // #region agent log
            try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateDatabaseInfo:check',message:'Checking databaseInfo element',data:{infoContainerFound:!!infoContainer},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'J'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
            // #endregion
            if (!infoContainer) return;
            
            fetch('/api/database/info')
                .then(r => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateDatabaseInfo:response',message:'Database API response',data:{status:r.status,ok:r.ok},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'J'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    return r.json();
                })
                .then(data => {
                    // #region agent log
                    try { fetch('http://localhost:7242/ingest/1947df6a-40d1-40c4-8642-5baf642ac136',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'admin.js:updateDatabaseInfo:success',message:'Database info fetched',data:{hasError:!!data.error},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'J'})}).catch(()=>{}); } catch(e) { console.error('Debug log error:', e); }
                    // #endregion
                    if (data.error) {
                        infoContainer.innerHTML = '<div style="color:#f44336;">Error: ' + data.error + '</div>';
                        return;
                    }
                    const range = data.min_date && data.max_date ? 
                        `${data.min_date.split(' ')[0]} to ${data.max_date.split(' ')[0]}` : 
                        'No data';
                    infoContainer.innerHTML = `
                        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:15px;">
                            <div><strong style="color:#888;">Size:</strong> <span style="color:#4caf50;">${data.size_mb.toFixed(2)} MB</span></div>
                            <div><strong style="color:#888;">Records:</strong> <span style="color:#4caf50;">${data.record_count.toLocaleString()}</span></div>
                            <div><strong style="color:#888;">Date Range:</strong> <span style="color:#4caf50;">${range}</span></div>
                        </div>
                    `;
                })
                .catch(e => {
                    infoContainer.innerHTML = '<div style="color:#f44336;">Error loading database info: ' + e + '</div>';
                });
        }
        
        function cleanupDatabase() {
            const days = prompt('Enter number of days to keep (records older than this will be deleted):', '30');
            if (!days || isNaN(days) || parseInt(days) < 1) {
                return;
            }
            if (!confirm(`Are you sure you want to delete all records older than ${days} days? This cannot be undone!`)) {
                return;
            }
            fetch('/api/database/cleanup', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({days: parseInt(days)})
            })
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        alert('Error: ' + data.error);
                    } else {
                        alert(`✅ ${data.message}\nNew database size: ${data.new_size_mb} MB`);
                        updateDatabaseInfo();
                    }
                })
                .catch(e => alert('Error: ' + e));
        }

        function cleanupDatabase() {
            const days = parseInt(document.getElementById('cleanupDays').value);
            if (!days || days < 1) {
                alert('Please enter a valid number of days (1-3650)');
                return;
            }
            if (!confirm(`Are you sure you want to delete all records older than ${days} days? This cannot be undone!`)) {
                return;
            }
            fetch('/api/database/cleanup', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({days: days})
            })
                .then(r => r.json())
                .then(data => {
                    if (data.error) {
                        alert('Error: ' + data.error);
                    } else {
                        alert(`✅ ${data.message}\nNew database size: ${data.new_size_mb} MB`);
                        updateDatabaseInfo();
                    }
                })
                .catch(e => alert('Error: ' + e));
        }

        function exportDatabase() {
            window.location.href = '/api/export/json';
        }

        function viewAdvancedConfig() {
            const configs = ["global_prefs", "cc_config", "app_config"];
            const configNames = {
                "global_prefs": "global_prefs_override.xml",
                "cc_config": "cc_config.xml",
                "app_config": "app_config.xml"
            };
            
            let content = 'BOINC Configuration Files\\n';
            content += '='.repeat(50) + '\\n\\n';
            
            Promise.all(configs.map(type => 
                fetch(`/api/config/view/${type}`)
                    .then(r => r.json())
                    .then(d => ({type, name: configNames[type], content: d.content || d.error || 'Error loading'}))
            )).then(results => {
                for (const result of results) {
                    content += `\n${result.name}\n`;
                    content += '-'.repeat(50) + '\\n';
                    content += result.content + '\\n\\n';
                }
                
                // Show in new window or alert (alert for simplicity)
                const newWindow = window.open('', '_blank', 'width=800,height=600');
                if (newWindow) {
                    const escapedContent = content.replace(/</g, '&lt;').replace(/>/g, '&gt;');
                    newWindow.document.write('<pre style="font-family:monospace; padding:20px; background:#000; color:#0f0; white-space:pre-wrap; word-wrap:break-word;">' + escapedContent + '</pre>');
                } else {
                    alert('Please allow popups to view configuration files');
                }
            }).catch(e => alert('Error loading config files: ' + e));
        }

        updateDatabaseInfo();
    </script>
</body>
</html>
"""
