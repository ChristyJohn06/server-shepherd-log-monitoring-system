from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import random
import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Week-4: store last 50 events
EVENT_HISTORY = []

def add_to_history(entry):
    EVENT_HISTORY.append(entry)
    if len(EVENT_HISTORY) > 50:
        EVENT_HISTORY.pop(0)

@app.get("/history")
def get_history():
    return {"history": EVENT_HISTORY}

@app.websocket("/ws/logs")
async def websocket_logs(websocket: WebSocket):
    await websocket.accept()
    requests = 0
    errors = 0

    while True:
        await asyncio.sleep(2)

        status_code = random.choice([200, 200, 404, 500])
        requests += random.randint(5, 15)
        if status_code >= 400:
            errors += 1

        log = {
            "requests": requests,
            "errors": errors,
            "status_code": status_code,
            "time": datetime.datetime.now().strftime("%H:%M:%S")
        }

        add_to_history(log)

        await websocket.send_json(log)
