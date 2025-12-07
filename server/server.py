from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import random
import datetime

app = FastAPI()

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simulate reading logs (replace with real file tail later)
async def generate_logs(websocket: WebSocket):
    await websocket.accept()
    while True:
        log = {
            "ip": f"127.0.0.{random.randint(1,100)}",
            "status_code": random.choice([200, 404, 500]),
            "timestamp": str(datetime.datetime.now())
        }
        await websocket.send_json(log)
        await asyncio.sleep(1)  # send every second

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await generate_logs(websocket)
