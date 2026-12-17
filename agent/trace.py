
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path


class Trace:
    def __init__(self, trace_dir: str | None = None):
        self.trace_dir = Path(
            trace_dir or os.getenv("TRACE_DIR", "data/traces")
        )
        self.trace_dir.mkdir(parents=True, exist_ok=True)

        self.request_id = str(uuid.uuid4())
        self.started_at = datetime.now(timezone.utc)

        self.data = {
            "request_id": self.request_id,
            "started_at": self.started_at.isoformat(),
            "steps": [],
            "tool_calls": [],
            "tokens_used": 0,
            "total_cost": 0.0,
            "stop_reason": None,
        }

        self._lock = threading.Lock()
        self._saved = False

    def add_step(self, step: dict) -> None:
        with self._lock:
            self.data["steps"].append(step)

    def add_tool_call(self, call: dict) -> None:
        with self._lock:
            self.data["tool_calls"].append(call)

    def add_tokens(self, count: int) -> None:
        if count < 0:
            raise ValueError("Token count cannot be negative.")

        with self._lock:
            self.data["tokens_used"] += count

    def finish(self, stop_reason: str) -> Path:
        with self._lock:
            if self._saved:
                raise RuntimeError("Trace has already been saved.")

            self.data["stop_reason"] = stop_reason
            self.data["finished_at"] = datetime.now(
                timezone.utc
            ).isoformat()

            output_path = self.trace_dir / (
                f"{self.started_at.strftime('%Y%m%dT%H%M%S')}_"
                f"{self.request_id}.jsonl"
            )

            with output_path.open("w", encoding="utf-8") as file:
                file.write(
                    json.dumps(self.data, ensure_ascii=False) + "\n"
                )

            self._saved = True

            return output_path
