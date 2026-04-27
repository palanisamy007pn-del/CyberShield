Chart.defaults.color = '#9ca3af';
Chart.defaults.font.family = "'Inter', sans-serif";

const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: { labels: { color: '#f3f4f6' } }
    }
};

let timelineChart, distributionChart, analyticsTimelineChart, analyticsDistChart;

function initCharts() {
    // Dashboard Timeline
    const tCtx = document.getElementById('timelineChart').getContext('2d');
    timelineChart = new Chart(tCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Threat Level',
                data: [],
                borderColor: '#ff006e',
                backgroundColor: 'rgba(255, 0, 110, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });

    // Dashboard Distribution
    const dCtx = document.getElementById('distributionChart').getContext('2d');
    distributionChart = new Chart(dCtx, {
        type: 'doughnut',
        data: {
            labels: ['Normal', 'DoS', 'Probe', 'R2L', 'U2R'],
            datasets: [{
                data: [0, 0, 0, 0, 0],
                backgroundColor: [
                    '#06d6a0', // Normal
                    '#ff006e', // DoS
                    '#ffbe0b', // Probe
                    '#8338ec', // R2L
                    '#ff006e'  // U2R
                ],
                borderWidth: 0
            }]
        },
        options: {
            ...commonOptions,
            cutout: '70%',
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
    
    // Analytics Charts
    const atCtx = document.getElementById('analyticsTimelineChart');
    if(atCtx) {
        analyticsTimelineChart = new Chart(atCtx.getContext('2d'), {
            type: 'bar',
            data: { labels: [], datasets: [{ label: 'Attacks', data: [], backgroundColor: '#ff006e' }] },
            options: commonOptions
        });
    }

    const adCtx = document.getElementById('analyticsDistChart');
    if(adCtx) {
        analyticsDistChart = new Chart(adCtx.getContext('2d'), {
            type: 'pie',
            data: { labels: [], datasets: [{ data: [], backgroundColor: ['#06d6a0','#ff006e','#ffbe0b','#8338ec','#ff006e'] }] },
            options: commonOptions
        });
    }
}

function updateTimelineChart(time, value) {
    if (!timelineChart) return;
    
    timelineChart.data.labels.push(time);
    timelineChart.data.datasets[0].data.push(value);
    
    if (timelineChart.data.labels.length > 20) {
        timelineChart.data.labels.shift();
        timelineChart.data.datasets[0].data.shift();
    }
    
    timelineChart.update('none'); // Update without full animation for performance
}

function updateDistributionChart(data) {
    if (!distributionChart) return;
    const labels = data.map(d => d.prediction);
    const counts = data.map(d => d.count);
    
    distributionChart.data.labels = labels;
    distributionChart.data.datasets[0].data = counts;
    distributionChart.update();
}

function updateAnalyticsCharts(timeline, dist) {
    if (analyticsTimelineChart && timeline) {
        analyticsTimelineChart.data.labels = timeline.map(t => t.minute);
        analyticsTimelineChart.data.datasets[0].data = timeline.map(t => t.attacks);
        analyticsTimelineChart.update();
    }
    if (analyticsDistChart && dist) {
        analyticsDistChart.data.labels = dist.map(d => d.prediction);
        analyticsDistChart.data.datasets[0].data = dist.map(d => d.count);
        analyticsDistChart.update();
    }
}
