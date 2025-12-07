import asyncio
import websockets
import json
import re

TCP_HOST = "127.0.0.1"
TCP_PORT = 9999       
WS_HOST = "127.0.0.1"
WS_PORT = 8001

clients = set()

STATUS_RE = re.compile(r'"[^"]*"\s+(\d{3})\b')
IP_RE = re.compile(r'^(\d+\.\d+\.\d+\.\d+)')

def parse_log_line(line: str) -> dict:
    parsed = {
        "raw": line,
        "status": None,
        "ip": None,
        "timestamp": None
    }
    m = STATUS_RE.search(line)
    if m:
        parsed["status"] = int(m.group(1))
    m2 = IP_RE.search(line)
    if m2:
        parsed["ip"] = m2.group(1)
    return parsed

async def handle_ws(websocket, path):
    clients.add(websocket)
    print("WebSocket client connected:", websocket.remote_address)
    try:
        await websocket.wait_closed()
    finally:
        clients.remove(websocket)
        print("WebSocket client disconnected")

async def handle_tcp(reader, writer):
    addr = writer.get_extra_info("peername")
    print("TCP client connected:", addr)
    try:
        while True:
            data = await reader.readline()
            if not data:
                break
            line = data.decode().rstrip("\n")
            print("TCP received:", line)
            parsed = parse_log_line(line)
            payload = json.dumps(parsed)
            if clients:
                
                await asyncio.gather(*[c.send(payload) for c in clients], return_exceptions=True)
    except Exception as e:
        print("TCP handler error:", e)
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except:
            pass
        print("TCP client disconnected:", addr)

async def tcp_server():
    server = await asyncio.start_server(handle_tcp, TCP_HOST, TCP_PORT)
    addr = server.sockets[0].getsockname()
    print(f"TCP server running on {addr}")
    async with server:
        await server.serve_forever()

async def main():
    ws_server = await websockets.serve(handle_ws, WS_HOST, WS_PORT)
    print(f"WebSocket server running on ws://{WS_HOST}:{WS_PORT}")
    await tcp_server()

if __name__ == "__main__":
    asyncio.run(main())
