# log_agent_tcp.py
import socket
import time
import json
import random

def generate_log():
    statuses = [200, 201, 400, 401, 403, 404, 500, 502]
    status = random.choice(statuses)
    paths = ["/", "/login", "/data", "/metrics", "/upload", "/health"]
    path = random.choice(paths)
    return {
        "status": status,
        "raw": f"GET {path} {status}"
    }

if __name__ == "__main__":
    HOST = "127.0.0.1"
    PORT = 9999
    print(f"Sending logs to TCP server at {HOST}:{PORT}...")
    while True:
        log = generate_log()
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((HOST, PORT))
            s.sendall(json.dumps(log).encode("utf-8"))
            s.close()
            print("Sent:", log)
        except Exception as e:
            print("Error sending log:", e)
        time.sleep(1)
