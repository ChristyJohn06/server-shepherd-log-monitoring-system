# Server Shepherd — Gamified Log Monitoring Dashboard

## Overview
This is a complete demo project:  
- A Python agent tails a log file and posts new lines to a FastAPI server  
- The server parses the lines, broadcasts via WebSocket  
- A React + p5.js frontend visualizes each log event as a “sheep”  
- Click a sheep to acknowledge (turns outlined)  

## Quickstart with Docker Compose
1. Copy `.env.example` to `.env` if planning to use it  
2. Run:
   ```bash
   docker-compose up --build
   ```
3. Open http://localhost:3000 to view the dashboard

## Quickstart (no Docker)
- **Server**
  ```bash
  cd server
  python -m venv .venv
  source .venv/bin/activate     
  pip install -r requirements.txt
  uvicorn main:app --reload --port 8000
  ```
- **Frontend**
  ```bash
  cd frontend
  npm install
  npm run dev -- --host
  ```
- **Agent**
  ```bash
  cd agent
  python tailer.py --file ../sample_logs/test.log --server http://localhost:8000
  ```
- **Test**
  Append a log line:
  ```bash
  echo '127.0.0.1 - - [26/Sep/2025:20:30:00 +0530] "GET / HTTP/1.1" 200 512 "-" "curl/7.68.0"' >> sample_logs/test.log
  ```
