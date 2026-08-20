import uuid
from datetime import datetime
from typing import List, Dict, Any
from core.policy_schema import ActionRequest
from core.policy_engine import Decision

class HITLQueue:
    def __init__(self):
        self._queue: Dict[str, Dict[str, Any]] = {}

    def submit(self, action: ActionRequest, decision: Decision) -> str:
        request_id = str(uuid.uuid4())
        self._queue[request_id] = {
            "request_id": request_id,
            "tool": action.tool,
            "params": action.params,
            "reason": decision.reason,
            "submitted_at": datetime.utcnow().isoformat() + "Z",
            "status": "pending"
        }
        return request_id

    def approve(self, request_id: str) -> None:
        if request_id in self._queue:
            self._queue[request_id]["status"] = "approved"

    def deny(self, request_id: str) -> None:
        if request_id in self._queue:
            self._queue[request_id]["status"] = "denied"

    def pending(self) -> List[Dict[str, Any]]:
        return [
            {
                "request_id": entry["request_id"],
                "tool": entry["tool"],
                "params": entry["params"],
                "reason": entry["reason"],
                "submitted_at": entry["submitted_at"]
            }
            for entry in self._queue.values()
            if entry["status"] == "pending"
        ]
