import asyncio
import logging
from typing import Any, Dict

from ..classes.state import job_status

logger = logging.getLogger(__name__)


def pause_job(job_id: str) -> bool:
    if not job_id:
        return False
    job_status[job_id]["paused"] = True
    job_status[job_id]["events"].append({"type": "paused", "job_id": job_id})
    logger.info("Job %s paused", job_id)
    return True


def resume_job(job_id: str) -> bool:
    if not job_id:
        return False
    job_status[job_id]["paused"] = False
    job_status[job_id]["events"].append({"type": "resumed", "job_id": job_id})
    logger.info("Job %s resumed", job_id)
    return True


async def wait_if_paused(job_id: str, node_name: str) -> None:
    """Block node execution while a job is paused."""
    if not job_id:
        return
    while job_status[job_id].get("paused"):
        logger.info("Job %s paused; node %s waiting...", job_id, node_name)
        await asyncio.sleep(0.5)

