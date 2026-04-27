let ws;

function initWebSocket() {
    const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    
    // Replace with your actual backend domain (without http/https)
    const remoteHost = 'your-backend-url.onrender.com'; 
    const wsUrl = isLocal 
        ? `${wsProtocol}//${window.location.host}/api/ws/threats`
        : `wss://${remoteHost}/api/ws/threats`;
    
    try {
        ws = new WebSocket(wsUrl);
        
        ws.onopen = () => {
            console.log('WebSocket connected');
            document.getElementById('ws-status').textContent = 'Connected';
            document.getElementById('ws-status').className = 'badge safe';
            document.querySelector('.status-indicator').className = 'status-indicator online';
        };
        
        ws.onclose = () => {
            console.log('WebSocket disconnected');
            document.getElementById('ws-status').textContent = 'Disconnected';
            document.getElementById('ws-status').className = 'badge critical';
            document.querySelector('.status-indicator').className = 'status-indicator offline';
            
            // Try to reconnect after 3 seconds
            setTimeout(initWebSocket, 3000);
        };
        
        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
        
        ws.onmessage = (event) => {
            const msg = JSON.parse(event.data);
            if (msg.type === 'detection') {
                handleNewDetection(msg.data);
            }
        };
    } catch (e) {
        console.error('Failed to setup WebSocket:', e);
    }
}
