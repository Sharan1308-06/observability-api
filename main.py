import time
import uuid
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="Observability API")

# ---------------------------------
# Configuration
# ---------------------------------

EMAIL = "24f3004140@ds.study.iitm.ac.in"
START_TIME = time.time()

# ---------------------------------
# Prometheus Counter
# ---------------------------------

http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

# ---------------------------------
# In-memory Log Storage
# ---------------------------------

logs = deque(maxlen=500)

# ---------------------------------
# Middleware
# ---------------------------------

@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())

    # Increment counter for EVERY request
    http_requests_total.inc()

    response = await call_next(request)

    log_entry = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id,
        "status": response.status_code,
    }

    logs.append(log_entry)

    # Helpful for debugging
    response.headers["X-Request-ID"] = request_id

    return response

# ---------------------------------
# Root
# ---------------------------------

@app.get("/")
def root():
    return {
        "message": "Observability API Running",
        "email": EMAIL
    }

# ---------------------------------
# Work Endpoint
# ---------------------------------

@app.get("/work")
def work(n: int = 1):
    if n < 0:
        n = 0

    # Simulate work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }

# ---------------------------------
# Health Check
# ---------------------------------

@app.get("/healthz")
def healthz():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }

# ---------------------------------
# Prometheus Metrics
# ---------------------------------

@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

# ---------------------------------
# Tail Logs
# ---------------------------------

@app.get("/logs/tail")
def tail_logs(limit: int = 10):
    limit = max(1, min(limit, 500))
    return list(logs)[-limit:]
