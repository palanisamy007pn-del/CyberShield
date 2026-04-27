# 🛡️ CyberShield — Intrusion Detection System

CyberShield is a state-of-the-art Network Intrusion Detection System (NIDS) powered by a Deep Learning **CNN-LSTM** architecture. It monitors network traffic, classifies threats in real-time, and provides a professional "Cyber Command Center" dashboard for security analysts.

## 🌟 Core Functionalities
- **📡 Live Feed**: A real-time stream of network traffic detections. It provides instant visibility into source IPs, prediction types, and severity levels as they happen, powered by WebSockets.
- **📜 Detection Logs**: A comprehensive historical record of all detected network events. Users can review, filter, and refresh the database-backed logs to audit past activities.
- **📊 Analytics**: Advanced data visualization using Chart.js. Includes attack distribution doughnut charts, threat timelines, and statistical summaries of traffic patterns.
- **⚙️ Settings**: Control center for the IDS. Allows adjusting the simulation speed in real-time, monitoring WebSocket connection status, and performing database maintenance (clearing logs).

## 🚀 Key Features
- **Deep Learning Core**: CNN-LSTM hybrid model for spatial-temporal traffic analysis.
- **5-Class Classification**: Identifies Normal traffic, DoS, Probe, R2L, and U2R attacks.
- **Real-Time SOC Dashboard**: Beautiful cyberpunk-themed HTML/CSS/JS frontend with glassmorphism.
- **Traffic Simulator**: Built-in data simulator to test the detection engine without needing live malicious traffic.
- **Persistent Storage**: Robust SQLite database for logging all network events.

## 🛠️ Technology Stack
- **Backend**: FastAPI, TensorFlow, SQLite, WebSockets
- **Frontend**: HTML5, Vanilla CSS, Vanilla JS, Chart.js
- **Model**: Keras/TensorFlow (Convolutional Neural Network + Long Short-Term Memory)

## 🏗️ Project Structure
```text
final_ids_level2/
├── backend/                # FastAPI Backend
│   ├── api/                # API Routes & WebSockets
│   ├── core/               # Database & Model Loading logic
│   ├── services/           # Detection & Simulation services
│   ├── main.py             # PROJECT MAIN - Entry point
│   └── ids_model.h5        # Trained CNN-LSTM Model
├── frontend/               # Dashboard Frontend
│   ├── css/                # Styles & Animations
│   ├── js/                 # Dashboard Logic & WebSockets
│   └── index.html          # Main Dashboard UI
├── training/               # Model Training Pipeline
│   └── train.py            # Training script
└── requirements.txt        # Project Dependencies
```

## ⚙️ How It Works
1.  **Backend Initialization**: Running `backend/main.py` starts the server, initializes the SQLite database, and loads the CNN-LSTM model.
2.  **Traffic Simulation**: The built-in simulator generates synthetic network traffic and feeds it into the detection engine.
3.  **Real-Time Update**: Detections are saved to the database and broadcasted to the frontend via WebSockets.
4.  **Live Monitoring**: The dashboard (index.html) receives updates and refreshes charts and logs instantly.

## 🚀 Installation & Setup
1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
2. **Start the Backend server**
   ```bash
   cd backend
   uvicorn main:app --reload
   ```
3. **Access the Dashboard**
   Open [http://127.0.0.1:8000](http://127.0.0.1:8000)

## 🎓 Training the Model
To train the model with your own dataset:
```bash
python training/train.py
```

## 📝 API Endpoints
- `GET /api/stats` - Dashboard metrics
- `GET /api/logs` - Full detection history
- `DELETE /api/logs` - Clear all history (Admin)
- `POST /api/detect` - Run prediction on features
- `POST /api/simulate/speed` - Update simulation rate
- `WS /ws/threats` - Real-time websocket stream

