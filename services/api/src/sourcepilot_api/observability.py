import logging
import time
from collections import Counter

from fastapi import Request

logger = logging.getLogger("sourcepilot.api")
request_counts: Counter[str] = Counter()
request_durations_ms: list[float] = []
model_usage: Counter[str] = Counter()


async def observe_request(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    request_counts[f"{request.method} {request.url.path}"] += 1
    request_durations_ms.append(duration_ms)
    response.headers["X-Process-Time-Ms"] = str(duration_ms)
    logger.info("request method=%s path=%s status=%s duration_ms=%s", request.method, request.url.path, response.status_code, duration_ms)
    return response


def metrics() -> dict:
    average = round(sum(request_durations_ms) / len(request_durations_ms), 2) if request_durations_ms else 0.0
    return {"requests": dict(request_counts), "total_requests": sum(request_counts.values()), "average_latency_ms": average, "model_usage": dict(model_usage)}


def record_model_usage(usage: dict) -> None:
    """Aggregate provider-reported token counts without retaining prompt or answer text."""
    for key in ("prompt_token_count", "candidates_token_count", "total_token_count"):
        value = usage.get(key)
        if isinstance(value, int) and value >= 0:
            model_usage[key] += value
