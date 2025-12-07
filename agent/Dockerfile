FROM python:3.11-slim
WORKDIR /app
COPY tailer.py /app/
RUN pip install requests
CMD ["python","/app/tailer.py","--file","/logs/test.log","--server","http://server:8000"]
