import json
import os
from datetime import datetime
from typing import List, Dict, Any
from core.policy_schema import ActionRequest
from core.policy_engine import Decision

class AuditLog:
    def __init__(self, log_filename: str = "audit_log.jsonl"):
        # Resolve path to the project root
        self.log_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
            log_filename
        )

    def record(self, action: ActionRequest, decision: Decision, executed: bool) -> None:
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "tool": action.tool,
            "params": action.params,
            "outcome": decision.outcome,
            "rule_id": decision.rule_id,
            "reason": decision.reason,
            "executed": executed
        }
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + '\n')

    def all_entries(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.log_path):
            return []
        
        entries = []
        with open(self.log_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
        return entries
