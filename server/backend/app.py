from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio, random, datetime, json

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"]
)

@app.get("/")
def root():
    return {"message": "Simulated backend running"}

@app.websocket("/ws/logs")
async def websocket_logs(ws: WebSocket):
    await ws.accept()
    print("[WS] frontend connected")
    try:
        while True:
            data = {
                "ip": f"192.168.0.{random.randint(1,254)}",
                "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                "status": random.choice([200, 200, 404, 500]),
                "method": random.choice(["GET","POST","PUT"]),
                "url": random.choice(["/","/api/data","/login","/metrics"])
            }
            await ws.send_text(json.dumps(data))
            await asyncio.sleep(2)
    except Exception as e:
        print("[WS] connection closed:", e)
