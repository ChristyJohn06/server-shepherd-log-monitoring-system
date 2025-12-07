import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import JSONResponse
import datetime
import json
import re
import time
from collections import deque

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello from Server Shepherd!"}

EVENTS = {}
NEXT_ID = 1

class ConnectionManager:
    def __init__(self):
        self.active = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocket):
        try:
            self.active.remove(websocket)
        except ValueError:
            pass

    async def broadcast(self, message: dict):
        data = json.dumps(message)
        to_remove = []
        for conn in list(self.active):
            try:
                await conn.send_text(data)
            except Exception:
                to_remove.append(conn)
        for r in to_remove:
            self.disconnect(r)

manager = ConnectionManager()

RECENT = deque()
WINDOW_SECONDS = 60
SPIKE_THRESHOLD = 30

STATUS_RE = re.compile(r'"\s(\d{3})\s')
IP_RE = re.compile(r'^(\d+\.\d+\.\d+\.\d+)')

def parse_log_line(line: str) -> dict:
    parsed = {
        "raw": line.strip(),
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "status": 0,
        "ip": None
    }
    m = STATUS_RE.search(line)
    if m:
        parsed["status"] = int(m.group(1))
    m2 = IP_RE.search(line)
    if m2:
        parsed["ip"] = m2.group(1)
    return parsed

@app.post("/ingest")
async def ingest(request: Request):
    global NEXT_ID
    body = await request.body()
    line = body.decode("utf-8")
    parsed = parse_log_line(line)
    
    event_id = NEXT_ID
    NEXT_ID += 1
    event = {
        "id": event_id,
        "parsed": parsed,
        "acknowledged": False,
        "received_at": datetime.datetime.utcnow().isoformat() + "Z"
    }
    EVENTS[event_id] = event

    now = time.time()
    RECENT.append(now)
    while RECENT and RECENT[0] < now - WINDOW_SECONDS:
        RECENT.popleft()

    if len(RECENT) > SPIKE_THRESHOLD:
        asyncio.create_task(manager.broadcast({
            "type": "spike",
            "count": len(RECENT),
            "window": WINDOW_SECONDS
        }))

    asyncio.create_task(manager.broadcast({
        "type": "event",
        "event": {"id": event_id, "status": parsed["status"], "short": parsed["raw"]}
    }))

    return JSONResponse({"status": "ok", "id": event_id})

@app.post("/ack/{event_id}")
async def acknowledge(event_id: int):
    if event_id not in EVENTS:
        return JSONResponse({"error": "not found"}, status_code=404)
    
    EVENTS[event_id]["acknowledged"] = True
    asyncio.create_task(manager.broadcast({"type": "ack", "event_id": event_id}))
    return {"status": "acknowledged", "id": event_id}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

