import time
import requests

SERVER_URL = "http://127.0.0.1:8000/ingest"
LOG_FILE = "sample.log"  

def tail_log():
    with open(LOG_FILE, "r") as f:
        f.seek(0, 2)  
        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                continue
            try:
                res = requests.post(SERVER_URL, data=line.encode("utf-8"))
                print(f"✅ Sent line: {line.strip()} | Response: {res.json()}")
            except Exception as e:
                print(f"⚠️ Error sending log: {e}")
                time.sleep(2)

if __name__ == "__main__":
    print("🐑 Log Agent started. Watching file:", LOG_FILE)
    tail_log()
