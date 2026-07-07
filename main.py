import json
import time
import uuid
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI()

EMAIL = "24f3004140@ds.study.iitm.ac.in"

# Startup time
START_TIME = time.time()

# Prometheus Counter
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

# Store last logs
logs = deque(maxlen=500)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())

    http_requests_total.inc()

    log = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id,
    }

    logs.append(log)

    response = await call_next(request)

    return response


@app.get("/")
def root():
    return {"message": "Observability API Running"}


@app.get("/work")
def work(n: int = 1):
    # simulate work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/logs/tail")
def tail(limit: int = 10):
    return list(logs)[-limit:]