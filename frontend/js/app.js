// Navigation logic
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
        e.preventDefault();
        
        // Update active nav
        document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
        item.classList.add('active');
        
        // Update section name in top bar
        document.querySelector('.top-bar h2').textContent = item.textContent.trim();
        
        // Show target section
        const targetId = item.getAttribute('data-target');
        document.querySelectorAll('.page-section').forEach(sec => sec.classList.remove('active'));
        document.getElementById(targetId).classList.add('active');
        
        if (targetId === 'dashboard') loadDashboardStats();
        if (targetId === 'logs') loadLogs();
        if (targetId === 'analytics') loadAnalytics();
    });
});

// Configuration for Deployment
const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
    ? '' 
    : 'https://your-backend-url.onrender.com'; // Change this after deploying backend

// API Calls
async function fetchApi(endpoint, options = {}) {
    try {
        const res = await fetch(`${API_BASE_URL}/api${endpoint}`, options);
        return await res.json();
    } catch (err) {
        console.error(`API Error (${endpoint}):`, err);
        return null;
    }
}

async function loadDashboardStats() {
    const data = await fetchApi('/stats');
    if (!data) return;
    
    // Update top cards
    document.getElementById('total-traffic').textContent = data.total;
    document.getElementById('active-threats').textContent = data.threats;
    document.getElementById('safe-traffic').textContent = data.safe;
    document.getElementById('threat-ratio').textContent = `${data.threat_ratio}%`;
    
    // Update distribution chart
    updateDistributionChart(data.distribution);
    
    // Update recent table
    const tbody = document.querySelector('#recent-table tbody');
    tbody.innerHTML = '';
    data.recent.forEach(addTableRow);
}

async function loadLogs() {
    const data = await fetchApi('/logs?limit=50');
    if (!data) return;
    
    const tbody = document.querySelector('#logs-table tbody');
    tbody.innerHTML = '';
    data.forEach(log => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>#${log.id}</td>
            <td>${log.timestamp}</td>
            <td class="feed-ip">${log.source_ip || '-'}</td>
            <td>${log.prediction}</td>
            <td>${log.confidence}%</td>
            <td><span class="badge ${log.severity}">${log.severity}</span></td>
        `;
        tbody.appendChild(tr);
    });
}

async function loadAnalytics() {
    const data = await fetchApi('/analytics');
    if (data) {
        updateAnalyticsCharts(data.timeline, data.distribution);
    }
}

// Handlers
function addTableRow(log) {
    const tbody = document.querySelector('#recent-table tbody');
    const tr = document.createElement('tr');
    tr.innerHTML = `
        <td>${log.timestamp.split(' ')[1] || log.timestamp}</td>
        <td class="feed-ip">${log.source_ip || '-'}</td>
        <td>${log.prediction}</td>
        <td>${log.confidence}%</td>
        <td><span class="badge ${log.severity}">${log.severity}</span></td>
    `;
    if (tbody.firstChild) {
        tbody.insertBefore(tr, tbody.firstChild);
    } else {
        tbody.appendChild(tr);
    }
    // keep only 10 rows
    while (tbody.children.length > 10) {
        tbody.removeChild(tbody.lastChild);
    }
}

function handleNewDetection(data) {
    // 1. Update live feed
    const feed = document.getElementById('live-feed');
    const item = document.createElement('div');
    item.className = `feed-item ${data.severity}`;
    
    const icon = data.severity === 'safe' ? '<i class="fa-solid fa-check text-success"></i>' : '<i class="fa-solid fa-triangle-exclamation text-danger"></i>';
    
    item.innerHTML = `
        <div style="display: flex; gap: 15px; align-items: center;">
            ${icon}
            <span class="feed-time">${data.timestamp.split(' ')[1]}</span>
            <span class="feed-ip">${data.source_ip}</span>
        </div>
        <div style="display: flex; gap: 15px; align-items: center;">
            <span class="feed-type">${data.prediction}</span>
            <span class="badge ${data.severity}">${data.severity}</span>
        </div>
    `;
    
    if (feed.firstChild) {
        feed.insertBefore(item, feed.firstChild);
    } else {
        feed.appendChild(item);
    }
    while (feed.children.length > 50) {
        feed.removeChild(feed.lastChild);
    }
    
    // 2. Update dashboard stats visually (simple increment)
    const totalEl = document.getElementById('total-traffic');
    const threatEl = document.getElementById('active-threats');
    const safeEl = document.getElementById('safe-traffic');
    const ratioEl = document.getElementById('threat-ratio');
    
    const total = parseInt(totalEl.textContent) + 1;
    totalEl.textContent = total;
    
    let threats = parseInt(threatEl.textContent);
    let safe = parseInt(safeEl.textContent);
    
    if (data.severity !== 'safe') {
        threats += 1;
        threatEl.textContent = threats;
        threatEl.classList.add('pulse-text');
        setTimeout(() => threatEl.classList.remove('pulse-text'), 500);
    } else {
        safe += 1;
        safeEl.textContent = safe;
        safeEl.classList.add('pulse-text');
        setTimeout(() => safeEl.classList.remove('pulse-text'), 500);
    }
    
    const ratio = total > 0 ? ((threats / total) * 100).toFixed(1) : 0;
    ratioEl.textContent = `${ratio}%`;
    
    // 3. Update timeline chart
    const threatLevel = data.severity === 'safe' ? 0 : (data.severity === 'warning' ? 1 : (data.severity === 'high' ? 2 : 3));
    updateTimelineChart(data.timestamp.split(' ')[1], threatLevel);
    
    // 4. Update recent table if on dashboard
    if (document.getElementById('dashboard').classList.contains('active')) {
        addTableRow(data);
    }
}

// Controls
document.getElementById('sim-start-btn').addEventListener('click', async () => {
    const res = await fetchApi('/simulate/start', { method: 'POST' });
    if (res) {
        document.getElementById('sim-start-btn').classList.add('hidden');
        document.getElementById('sim-stop-btn').classList.remove('hidden');
        console.log("Simulation Started");
    }
});

document.getElementById('sim-stop-btn').addEventListener('click', async () => {
    const res = await fetchApi('/simulate/stop', { method: 'POST' });
    if (res) {
        document.getElementById('sim-stop-btn').classList.add('hidden');
        document.getElementById('sim-start-btn').classList.remove('hidden');
        console.log("Simulation Stopped");
    }
});

document.getElementById('refresh-logs').addEventListener('click', loadLogs);

document.getElementById('speed-slider').addEventListener('input', (e) => {
    const val = e.target.value;
    document.getElementById('speed-value').textContent = `${val}x`;
});

document.getElementById('speed-slider').addEventListener('change', async (e) => {
    await fetchApi('/simulate/speed', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ speed: e.target.value })
    });
});

document.getElementById('clear-logs-btn').addEventListener('click', async () => {
    if (confirm('Are you sure you want to clear all detection logs? This cannot be undone.')) {
        await fetchApi('/logs', { method: 'DELETE' });
        alert('Logs cleared successfully.');
        location.reload();
    }
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    initWebSocket();
    loadDashboardStats();
    
    // Check initial simulation state (just assuming stopped for now)
});
