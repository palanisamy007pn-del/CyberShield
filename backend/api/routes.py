from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.predictor import predict_attack
from core.database import get_stats, get_logs, get_analytics, insert_detection
from services.simulator import simulator
from datetime import datetime
import random

router = APIRouter()

@router.get("/stats")
async def stats():
    return await get_stats()

@router.get("/logs")
async def logs(limit: int = 100, offset: int = 0):
    return await get_logs(limit, offset)

@router.get("/analytics")
async def analytics():
    return await get_analytics()

@router.delete("/logs")
async def clear_all_logs():
    from core.database import clear_logs
    await clear_logs()
    return {"status": "Logs cleared"}

@router.post("/detect")
async def detect(data: dict):
    features = data.get("features", [random.random() for _ in range(20)])
    result = predict_attack(features)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ip = data.get("source_ip", f"192.168.1.{random.randint(1, 255)}")
    
    await insert_detection(
        timestamp=now,
        prediction=result["prediction"],
        confidence=result["confidence"],
        severity=result["severity"],
        source_ip=ip
    )
    return result

@router.post("/simulate/start")
async def start_simulation():
    await simulator.start()
    return {"status": "Simulation started"}

@router.post("/simulate/stop")
async def stop_simulation():
    simulator.stop()
    return {"status": "Simulation stopped"}

@router.post("/simulate/speed")
async def update_speed(data: dict):
    speed = data.get("speed", 1.0)
    simulator.speed = float(speed)
    return {"status": "Speed updated", "speed": simulator.speed}

@router.websocket("/ws/threats")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    await simulator.connect_websocket(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        simulator.disconnect_websocket(websocket)
