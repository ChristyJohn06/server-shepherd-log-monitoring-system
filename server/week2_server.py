import asyncio
import json

clients = []

async def handle_connection(reader, writer):
    clients.append(writer)
    addr = writer.get_extra_info('peername')
    print(f"New client connected: {addr}")
    try:
        while True:
            data = await reader.readline()
            if not data:
                break
            message = data.decode().strip()
            print("Received:", message)
            await broadcast_log(message)
    except:
        pass
    finally:
        clients.remove(writer)
        writer.close()
        await writer.wait_closed()
        print(f"Client disconnected: {addr}")

async def broadcast_log(log_line):
    log_json = {"raw": log_line}
    message = json.dumps(log_json)
    print("Broadcasting:", message)
    for client in clients:
        try:
            client.write(message.encode() + b'\n')
            await client.drain()
        except:
            clients.remove(client)

async def tcp_server():
    server = await asyncio.start_server(handle_connection, '0.0.0.0', 9999)
    addr = server.sockets[0].getsockname()
    print(f"TCP Server running on {addr}")
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(tcp_server())
