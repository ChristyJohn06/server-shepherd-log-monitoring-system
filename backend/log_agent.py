import socket
import time
import os
import json
import re

LOG_FILE_PATH = "sample.log"   
SERVER_HOST = "127.0.0.1"      
SERVER_PORT = 9000             

def parse_log_line(line: str):
    """
    Parses a standard NGINX-style log line into structured JSON.
    Example log line:
    127.0.0.1 - - [28/Oct/2025:14:00:00 +0530] "GET /index.html HTTP/1.1" 200 1024
    """
    pattern = (
        r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\S+) (?P<url>\S+) \S+" '
        r'(?P<status>\d{3}) (?P<size>\S+)'
    )
    match = re.match(pattern, line)
    if match:
        return match.groupdict()
    return {"raw": line.strip()}

def tail_log_and_send():
    """Continuously read new lines from a log file and send structured JSON to the backend."""
    if not os.path.exists(LOG_FILE_PATH):
        print(f"[ERROR] Log file not found: {LOG_FILE_PATH}")
        return

    print(f"[INFO] Connecting to backend at {SERVER_HOST}:{SERVER_PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((SERVER_HOST, SERVER_PORT))
        print("[INFO] Connected successfully.")
        with open(LOG_FILE_PATH, "r") as f:
            f.seek(0, os.SEEK_END)  
            while True:
                line = f.readline()
                if not line:
                    time.sleep(0.5)
                    continue
                data = parse_log_line(line)
                json_data = json.dumps(data)
                s.sendall(json_data.encode("utf-8") + b"\n")
                print("[SENT]", json_data)

if __name__ == "__main__":
    tail_log_and_send()
