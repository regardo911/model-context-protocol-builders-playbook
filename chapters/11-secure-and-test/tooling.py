# tooling.py: error handling, logging, rate limits and retries, shared by every tool file
import asyncio
import functools
import logging
import os
import random
import time
from collections import defaultdict

import httpx2

from mcp import MCPError
from mcp.server.mcpserver.exceptions import ToolError

logger = logging.getLogger("mcp-server")


def handle_errors(func):
    """Turn any unplanned exception into a clean tool error. Details go to the log only."""

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except (ToolError, MCPError):
            raise
        except Exception as e:
            logger.exception("Unexpected error in %s", func.__name__)
            raise ToolError("The tool failed. The details are in the server log.") from e

    return wrapper


def setup_logging() -> None:
    """Log to a file, and send warnings to stderr. Never log to stdout: stdio uses it for messages.
    Set LOG_FILE to an empty string in the cloud. Then every line goes to stderr, where the platform reads it."""
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    console_handler = logging.StreamHandler()  # stderr
    console_handler.setFormatter(formatter)
    logger.setLevel(logging.INFO)
    logger.addHandler(console_handler)
    logger.propagate = False

    log_file = os.environ.get("LOG_FILE", "mcp_server.log")
    if log_file:
        console_handler.setLevel(logging.WARNING)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        # The SDK logs calls it rejects before your function runs. Keep those in the same file.
        logging.getLogger("mcp.server.mcpserver").addHandler(file_handler)


def log_tool_call(func):
    """Log the tool name, the duration and the result. Argument values stay out of the log."""

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start = time.perf_counter()
        logger.info("Tool call: %s | args: %s", func.__name__, sorted(kwargs))
        try:
            result = await func(*args, **kwargs)
        except Exception as e:
            logger.error("Tool error: %s | %.2fs | %s", func.__name__, time.perf_counter() - start, e)
            raise
        logger.info(
            "Tool success: %s | %.2fs | %d characters",
            func.__name__,
            time.perf_counter() - start,
            len(str(result)),
        )
        return result

    return wrapper


class RateLimiter:
    def __init__(self, max_calls: int, window_seconds: int):
        self.max_calls = max_calls
        self.window = window_seconds
        self.calls: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str) -> None:
        now = time.monotonic()
        self.calls[key] = [t for t in self.calls[key] if t > now - self.window]
        if len(self.calls[key]) >= self.max_calls:
            raise ToolError(f"Rate limit reached for {key}: {self.max_calls} calls in {self.window} seconds.")
        self.calls[key].append(now)


async def retry_with_backoff(func, max_retries: int = 3, base_delay: float = 1.0):
    """Retry a read after a network error, HTTP 429 or HTTP 5xx. Do not use it for writes."""
    for attempt in range(max_retries):
        try:
            return await func()
        except (httpx2.TransportError, httpx2.HTTPStatusError) as e:
            status = e.response.status_code if isinstance(e, httpx2.HTTPStatusError) else None
            retryable = status is None or status == 429 or status >= 500
            if not retryable or attempt == max_retries - 1:
                raise
            delay = base_delay * (2**attempt) + random.uniform(0, 0.5)
            logger.warning("Attempt %d failed: %s. Retrying in %.1fs", attempt + 1, e, delay)
            await asyncio.sleep(delay)
