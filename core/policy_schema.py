from typing import Literal, List
from pydantic import BaseModel
import yaml

class ActionRequest(BaseModel):
    tool: str
    params: dict

class PolicyRule(BaseModel):
    id: str
    tool: str
    condition: str
    outcome: Literal["block", "require_hitl", "log_and_allow"]
    reason: str

def load_rules(path: str) -> List[PolicyRule]:
    with open(path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    if not data:
        return []
    if isinstance(data, dict) and 'rules' in data:
        data = data['rules']
    return [PolicyRule(**rule) for rule in data]
