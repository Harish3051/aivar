from typing import Literal
from pydantic import BaseModel
from core.policy_schema import ActionRequest, PolicyRule

class Decision(BaseModel):
    outcome: Literal["block", "require_hitl", "log_and_allow", "allow"]
    rule_id: str | None
    reason: str

def evaluate(action: ActionRequest, rules: list[PolicyRule]) -> Decision:
    for rule in rules:
        if rule.tool != action.tool and rule.tool != "*":
            continue
            
        try:
            # Safely eval the condition string with no builtins
            is_match = eval(
                rule.condition,
                {"__builtins__": {}},
                {"params": action.params}
            )
            
            if is_match:
                return Decision(
                    outcome=rule.outcome,
                    rule_id=rule.id,
                    reason=rule.reason
                )
        except Exception:
            # Treat eval errors (e.g. key errors, syntax errors) as a non-match
            pass
            
    return Decision(
        outcome="allow",
        rule_id=None,
        reason="No matching rule"
    )
