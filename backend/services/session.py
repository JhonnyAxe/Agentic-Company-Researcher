from __future__ import annotations

import copy
import logging
from datetime import datetime
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class SessionService:
    """Simple session/state store with optional persistence hook."""

    def __init__(self, persistence=None) -> None:
        # persistence can be a MongoDBService-like object; optional
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._persistence = persistence

    def start_session(self, job_id: str, input_state: Dict[str, Any]) -> None:
        """Initialize a session entry."""
        self._sessions[job_id] = {
            "input": copy.deepcopy(input_state),
            "state": None,
            "updated_at": datetime.utcnow().isoformat(),
        }
        if self._persistence:
            try:
                # Store minimal marker in jobs collection if available
                self._persistence.update_job(
                    job_id=job_id,
                    status="pending",
                    result={"session_started": True},
                )
            except Exception as exc:
                logger.warning("Failed to persist session start: %s", exc)

    def save_state(self, job_id: str, state: Dict[str, Any]) -> None:
        """Save a compact snapshot of the state for resume/debug."""
        if not job_id:
            return
        snapshot = self._compact_state(state)
        self._sessions[job_id] = {
            "input": self._sessions.get(job_id, {}).get("input"),
            "state": snapshot,
            "updated_at": datetime.utcnow().isoformat(),
        }
        if self._persistence:
            try:
                self._persistence.update_job(job_id=job_id, result={"state_snapshot": snapshot})
            except Exception as exc:
                logger.warning("Failed to persist state snapshot: %s", exc)

    def load_state(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Return last known state snapshot."""
        return self._sessions.get(job_id, {}).get("state")

    def _compact_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Create a lighter-weight snapshot to avoid oversized storage."""
        compact: Dict[str, Any] = {}

        for key, value in state.items():
            if key == "messages" and isinstance(value, list):
                # Keep last few messages, truncate content to 1000 chars for storage
                truncated = []
                for msg in value[-5:]:
                    content = getattr(msg, "content", str(msg))
                    truncated.append(str(content)[:1000])
                compact[key] = truncated
                continue

            if key.endswith("_data") or key.startswith("curated_"):
                # Only store counts to avoid large payloads
                try:
                    compact[key] = len(value)
                except Exception:
                    compact[key] = "unknown_size"
                continue

            if key == "report":
                compact[key] = str(value)[:4000]
                continue

            # Keep scalar or short values as-is
            if isinstance(value, (str, int, float, bool)) or value is None:
                compact[key] = value
                continue

            # Default: shallow copy (avoids mutating the live state)
            try:
                compact[key] = copy.deepcopy(value)
            except Exception:
                compact[key] = str(value)[:1000]

        return compact
