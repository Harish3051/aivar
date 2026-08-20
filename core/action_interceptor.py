import os
from core.policy_schema import ActionRequest, load_rules
from core.policy_engine import evaluate, Decision
from core.audit_log import AuditLog
from core.hitl_queue import HITLQueue
import core.tools as tools

# Cache rules at module level
_rules = None

# Global instances for the interceptor
audit_log = AuditLog()
hitl_queue = HITLQueue()

def get_rules():
    global _rules
    if _rules is None:
        yaml_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
            "policy.yaml"
        )
        _rules = load_rules(yaml_path)
    return _rules

def dispatch(tool: str, params: dict, dry_run: bool = False) -> dict:
    # returns {"decision": Decision, "executed": bool, "result": str|None, "would_execute": bool}
    action = ActionRequest(tool=tool, params=params)
    rules = get_rules()
    
    decision = evaluate(action, rules)
    
    executed = False
    result = None
    would_execute = False
    
    if decision.outcome == "block":
        pass
    elif decision.outcome == "require_hitl":
        if not dry_run:
            hitl_queue.submit(action, decision)
    elif decision.outcome in ("log_and_allow", "allow"):
        would_execute = True
        if not dry_run:
            func = getattr(tools, tool)
            result = func(**params)
            executed = True
            
    # Always log, regardless of outcome or dry_run
    audit_log.record(action, decision, executed)
    
    return {
        "decision": decision,
        "executed": executed,
        "result": result,
        "would_execute": would_execute
    }
