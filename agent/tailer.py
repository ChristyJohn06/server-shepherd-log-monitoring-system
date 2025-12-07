import time
import requests
import argparse
import os

DEFAULT_SERVER = "http://localhost:8000"

def follow(filename):
    with open(filename, "r") as f:
        f.seek(0, os.SEEK_END)
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.2)
                continue
            yield line

def main(logfile, server_url):
    print(f"Starting tailer: {logfile} -> {server_url}/ingest")
    for line in follow(logfile):
        try:
            resp = requests.post(server_url + "/ingest", data=line.encode("utf-8"), timeout=5)
            if resp.status_code != 200:
                print("Server responded:", resp.status_code, resp.text)
        except Exception as e:
            print("Failed to send:", e)
            time.sleep(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", "-f", required=True, help="Path to log file")
    parser.add_argument("--server", "-s", default=DEFAULT_SERVER, help="Server URL")
    args = parser.parse_args()
    main(args.file, args.server)
