import logging
import time
from datetime import datetime
from typing import Any, Awaitable, Callable, Dict

import inspect

from ..classes.state import job_status
from .control import wait_if_paused

logger = logging.getLogger(__name__)


def instrument_async_node(
    node_fn: Callable[[Dict[str, Any]], Awaitable[Dict[str, Any]]],
    node_name: str,
) -> Callable[[Dict[str, Any]], Awaitable[Dict[str, Any]]]:
    """Wrap an async node function with timing + lightweight metrics."""

    async def _wrapper(state: Dict[str, Any]) -> Dict[str, Any]:
        start = time.perf_counter()
        job_id = state.get("job_id")
        try:
            await wait_if_paused(job_id, node_name)
            result = node_fn(state)
            # Support both coroutine and async generator node functions
            if inspect.isasyncgen(result):
                last_value: Any = None
                async for item in result:
                    last_value = item
                return last_value or {}
            if inspect.isawaitable(result):
                return await result
            return result
        finally:
            duration = time.perf_counter() - start
            _record_metric(job_id, node_name, duration)

    return _wrapper


def _record_metric(job_id: str, node_name: str, duration: float) -> None:
    duration_sec = round(duration, 3)
    logger.info("[metrics] node=%s job_id=%s duration=%.3fs", node_name, job_id, duration_sec)
    if job_id and job_id in job_status:
        job_entry = job_status[job_id]
        job_entry.setdefault("metrics", {})[node_name] = {
            "last_duration_sec": duration_sec,
            "last_completed_at": datetime.utcnow().isoformat(),
        }
        job_entry.setdefault("events", []).append(
            {"type": "metric", "node": node_name, "duration_sec": duration_sec}
        )
