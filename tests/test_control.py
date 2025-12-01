import asyncio
import time

from backend.classes.state import job_status
from backend.utils.control import pause_job, resume_job, wait_if_paused


def test_pause_resume_flags_and_events_are_recorded():
    job_id = "test-pause"
    job_status.pop(job_id, None)
    _ = job_status[job_id]

    pause_job(job_id)
    assert job_status[job_id]["paused"] is True
    assert job_status[job_id]["events"][-1] == {"type": "paused", "job_id": job_id}

    resume_job(job_id)
    assert job_status[job_id]["paused"] is False
    assert job_status[job_id]["events"][-1] == {"type": "resumed", "job_id": job_id}

    job_status.pop(job_id, None)


def test_wait_if_paused_blocks_until_resumed():
    job_id = "test-wait"
    job_status.pop(job_id, None)
    _ = job_status[job_id]
    pause_job(job_id)

    async def run_wait():
        async def resume_later():
            await asyncio.sleep(0.1)
            resume_job(job_id)

        resume_task = asyncio.create_task(resume_later())
        start = time.perf_counter()
        await wait_if_paused(job_id, "node")
        elapsed = time.perf_counter() - start
        await resume_task
        return elapsed

    elapsed = asyncio.run(run_wait())
    assert elapsed >= 0.45
    assert job_status[job_id]["paused"] is False

    job_status.pop(job_id, None)
