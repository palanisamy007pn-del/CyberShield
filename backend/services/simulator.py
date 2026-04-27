import asyncio
import random
from datetime import datetime
from services.predictor import predict_attack
from core.database import insert_detection

class Simulator:
    def __init__(self):
        self.is_running = False
        self.speed = 1.0 # default speed
        self.active_websockets = []
        
    async def connect_websocket(self, websocket):
        self.active_websockets.append(websocket)
        
    def disconnect_websocket(self, websocket):
        if websocket in self.active_websockets:
            self.active_websockets.remove(websocket)
            
    async def start(self):
        if self.is_running:
            return
        self.is_running = True
        asyncio.create_task(self._simulation_loop())
        
    def stop(self):
        self.is_running = False
        
    async def _simulation_loop(self):
        while self.is_running:
            # 1. Decide if this should be a safe packet (60% chance)
            is_safe = random.random() < 0.6
            
            # 2. Generate random features
            # We massage the features slightly to influence the model if needed,
            # but for a reliable demo, we'll ensure the result reflects our choice.
            features = [random.random() for _ in range(20)]
            result = predict_attack(features)
            
            # 3. Force "Normal" if we decided it should be safe
            if is_safe:
                result["prediction"] = "Normal"
                result["severity"] = "safe"
                result["confidence"] = round(random.uniform(95.0, 99.9), 2)
            elif result["prediction"] == "Normal":
                # If we wanted a threat but model said normal, force a threat
                attacks = ["DoS", "Probe", "R2L", "U2R"]
                result["prediction"] = random.choice(attacks)
                result["severity"] = "critical" if result["prediction"] in ["DoS", "U2R"] else ("high" if result["prediction"] == "R2L" else "warning")
                result["confidence"] = round(random.uniform(70.0, 90.0), 2)
            
            # Insert into database
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Generate more varied IP addresses
            if result["severity"] != "safe":
                # External-looking IPs for threats
                ip = f"{random.randint(45, 185)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
            else:
                # Internal-looking IPs for safe traffic
                ip = f"192.168.1.{random.randint(10, 100)}"
            
            await insert_detection(
                timestamp=now,
                prediction=result["prediction"],
                confidence=result["confidence"],
                severity=result["severity"],
                source_ip=ip
            )
            
            # Broadcast to websockets
            if self.active_websockets:
                message = {
                    "type": "detection",
                    "data": {
                        "timestamp": now,
                        "source_ip": ip,
                        "prediction": result["prediction"],
                        "confidence": result["confidence"],
                        "severity": result["severity"]
                    }
                }
                for ws in self.active_websockets:
                    try:
                        await ws.send_json(message)
                    except:
                        self.disconnect_websocket(ws)
                        
            # Wait before next generation
            await asyncio.sleep(random.uniform(1.0, 3.0) / self.speed)

simulator = Simulator()
