import logging
import time
from collections import deque
from threading import Lock

from fastapi import Request
from prometheus_client import Counter, Histogram

logger = logging.getLogger(__name__)

REQUEST_COUNT = Counter(
    "bookbeats_http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_DURATION = Histogram(
    "bookbeats_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
)

SERVER_ERRORS_TOTAL = Counter(
    "bookbeats_server_errors_total",
    "Total number of HTTP 5xx server errors",
    ["method", "endpoint"],
)

server_errors = deque()
lock = Lock()

ERROR_THRESHOLD = 5
ERROR_WINDOW = 300

last_alert_time = 0
ALERT_COOLDOWN = 600


def record_server_error():
    global last_alert_time

    now = time.time()

    with lock:
        server_errors.append(now)

        while server_errors and now - server_errors[0] > ERROR_WINDOW:
            server_errors.popleft()

        error_count = len(server_errors)

        should_alert = (
            error_count > ERROR_THRESHOLD
            and now - last_alert_time >= ALERT_COOLDOWN
        )

        if should_alert:
            last_alert_time = now

    return should_alert, error_count


async def send_server_alert(message: str):
    """Send a server alert through Telegram."""
    try:
        from .alerts import send_telegram_alert

        sent = await send_telegram_alert(message)

        if not sent:
            logger.error("Telegram server alert was not delivered.")

    except Exception:
        logger.exception("Failed to send server alert.")


async def monitor_request_errors(request: Request, call_next):
    """Collect Prometheus request metrics and monitor server errors."""

    start_time = time.perf_counter()

    method = request.method

    endpoint = request.url.path

    try:
        response = await call_next(request)

        status_code = response.status_code
        duration = time.perf_counter() - start_time

        REQUEST_COUNT.labels(
            method=method,
            endpoint=endpoint,
            status=str(status_code),
        ).inc()

        REQUEST_DURATION.labels(
            method=method,
            endpoint=endpoint,
        ).observe(duration)

        if status_code >= 500:
            SERVER_ERRORS_TOTAL.labels(
                method=method,
                endpoint=endpoint,
            ).inc()

            should_alert, error_count = record_server_error()

            if should_alert:
                await send_server_alert(
                    "🚨 BOOKBEATS SERVER ALERT\n\n"
                    "Metric: Server errors in the last 5 minutes\n"
                    f"Actual value: {error_count} errors\n"
                    f"Threshold: More than {ERROR_THRESHOLD} errors\n"
                    f"Latest endpoint: {method} {endpoint}"
                )

        return response

    except Exception:
        duration = time.perf_counter() - start_time

        REQUEST_COUNT.labels(
            method=method,
            endpoint=endpoint,
            status="500",
        ).inc()

        REQUEST_DURATION.labels(
            method=method,
            endpoint=endpoint,
        ).observe(duration)

        SERVER_ERRORS_TOTAL.labels(
            method=method,
            endpoint=endpoint,
        ).inc()

        should_alert, error_count = record_server_error()

        if should_alert:
            await send_server_alert(
                "🚨 BOOKBEATS SERVER ALERT\n\n"
                "Metric: Server errors in the last 5 minutes\n"
                f"Actual value: {error_count} errors\n"
                f"Threshold: More than {ERROR_THRESHOLD} errors\n"
                f"Latest endpoint: {method} {endpoint}"
            )

        raise