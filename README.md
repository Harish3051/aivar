# Action Guardrail

Action Guardrail is a simulation environment for enforcing policy rules on LLM agent actions (tool calls) *before* they are executed. Traditional guardrails focus on text generation; this project demonstrates how to intercept an agent's intended tool calls, evaluate them against a declarative policy, and securely control execution.

## Policy Outcomes

The policy engine evaluates actions and enforces one of three outcomes:
- **`block`**: The action is deemed unsafe and is rejected outright. Execution is prevented.
- **`require_hitl`**: The action is paused and placed in a Human-In-The-Loop (HITL) queue for manual review. It will not execute until an admin approves it.
- **`log_and_allow`**: The action is allowed to proceed normally, but a record is securely logged for auditing purposes.

*(Note: There is also a default `allow` outcome if no specific rule matches).*

## Running Locally

To run the Action Guardrail interactive simulation locally:

1. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the Streamlit application:
   ```bash
   streamlit run app.py
   ```

## Adding Custom Rules

The policy rules are defined declaratively in `policy.yaml` at the project root. You can easily add new rules by appending to this file. 

A rule structure looks like this:
```yaml
- id: my_custom_rule
  tool: the_tool_name # Use "*" to apply to all tools
  condition: "params['some_key'] == 'some_value'" # A Python-safe expression evaluated against the action's params
  outcome: block # Can be: block, require_hitl, log_and_allow
  reason: "Explanation of why this rule was triggered"
```
The policy engine dynamically loads this file, so simply edit and save `policy.yaml`, then try dispatching a custom action in the UI to see your new rule in effect!
