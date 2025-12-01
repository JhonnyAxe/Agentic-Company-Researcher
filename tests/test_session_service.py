from backend.services.session import SessionService


class DummyMessage:
    def __init__(self, content: str) -> None:
        self.content = content


def test_session_snapshot_is_compact():
    service = SessionService()
    job_id = "session-job"
    service.start_session(job_id, {"company": "TestCo"})

    long_content = "x" * 1500
    messages = [DummyMessage(f"{i}-{long_content}") for i in range(6)]
    state = {
        "messages": messages,
        "curated_news_data": {"a": 1, "b": 2, "c": 3},
        "report": "r" * 5001,
        "random_list": [1, 2, 3],
    }

    service.save_state(job_id, state)
    snapshot = service.load_state(job_id)

    assert snapshot is not None
    assert len(snapshot["messages"]) == 5
    assert all(len(msg) <= 1000 for msg in snapshot["messages"])
    assert snapshot["curated_news_data"] == 3
    assert len(snapshot["report"]) == 4000
    assert snapshot["random_list"] == [1, 2, 3]
