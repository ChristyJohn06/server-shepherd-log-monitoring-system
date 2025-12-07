import time
import requests
import random

LOG_LINES = [
    '127.0.0.1 - - [09/Oct/2025:10:00:00 +0000] "GET /index.html HTTP/1.1" 200 -',
    '127.0.0.1 - - [09/Oct/2025:10:00:01 +0000] "POST /login HTTP/1.1" 302 -',
    '127.0.0.1 - - [09/Oct/2025:10:00:02 +0000] "GET /dashboard HTTP/1.1" 500 -',
    '192.168.1.2 - - [09/Oct/2025:10:00:03 +0000] "GET /status HTTP/1.1" 404 -'
]

SERVER_URL = "http://127.0.0.1:8000/ingest"

while True:
    line = random.choice(LOG_LINES)
    try:
        res = requests.post(SERVER_URL, data=line.encode("utf-8"))
        print(res.text)
    except Exception as e:
        print("Error sending log:", e)
    time.sleep(2)
