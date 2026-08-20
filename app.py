import streamlit as st
import pandas as pd
from core.action_interceptor import dispatch, hitl_queue
from core.audit_log import AuditLog
from simulation.scenarios import run_all_scenarios

# Create a local audit log instance for reading (stateless, reads from file)
audit_log = AuditLog()

st.set_page_config(page_title="Action Guardrail", layout="wide")

st.title("Action Guardrail — Live Demo")
st.write("A demonstration of pre-execution policy evaluation on agent tool calls.")

st.header("Simulation")
dry_run = st.checkbox("Dry Run Mode", value=False)

if st.button("Run All Scenarios"):
    results = run_all_scenarios(dry_run=dry_run)
    
    data = []
    for r in results:
        dec = r["decision"]
        scenario = r.get("scenario_name", "")
        
        # Deduce tool from scenario name for display purposes
        # since it's not returned by dispatch directly
        tool = "unknown"
        if "delete" in scenario.lower(): tool = "db_delete"
        elif "email" in scenario.lower(): tool = "send_email"
        elif "read" in scenario.lower(): tool = "read_file"
            
        row = {
            "scenario_name": scenario,
            "tool": tool,
            "outcome": dec.outcome,
            "rule_id": dec.rule_id,
            "reason": dec.reason,
            "executed": r["executed"]
        }
        if dry_run:
            row["would_execute"] = r.get("would_execute", False)
        data.append(row)
        
    df = pd.DataFrame(data)
    
    def color_coding(row):
        outcome = row['outcome']
        if outcome == 'block':
            color = 'background-color: rgba(255, 0, 0, 0.2)' # red
        elif outcome == 'require_hitl':
            color = 'background-color: rgba(255, 255, 0, 0.2)' # yellow
        elif outcome in ['allow', 'log_and_allow']:
            color = 'background-color: rgba(0, 255, 0, 0.2)' # green
        else:
            color = ''
        return [color] * len(row)
        
    st.dataframe(df.style.apply(color_coding, axis=1), use_container_width=True)

st.header("Pending HITL Reviews")
pending = hitl_queue.pending()
if pending:
    for item in pending:
        col1, col2, col3 = st.columns([4, 1, 1])
        with col1:
            st.write(f"**{item['tool']}** | {item['reason']} | Params: {item['params']}")
        with col2:
            if st.button("Approve", key=f"app_{item['request_id']}"):
                hitl_queue.approve(item['request_id'])
                st.rerun()
        with col3:
            if st.button("Deny", key=f"den_{item['request_id']}"):
                hitl_queue.deny(item['request_id'])
                st.rerun()
else:
    st.info("No pending reviews.")

st.header("Custom Action Dispatcher")
tool_choice = st.selectbox("Select Tool", ["db_delete", "send_email", "read_file"])

params = {}
if tool_choice == "db_delete":
    count = st.number_input("Record Count", value=1, min_value=1)
    params = {"record_count": count}
elif tool_choice == "send_email":
    to_addr = st.text_input("To", "someone@company.com")
    subject = st.text_input("Subject", "Hello")
    body = st.text_area("Body", "Message...")
    params = {"to": to_addr, "subject": subject, "body": body}
elif tool_choice == "read_file":
    path = st.text_input("Path", "/data/normal.txt")
    params = {"path": path}

if st.button("Dispatch Custom Action"):
    res = dispatch(tool_choice, params, dry_run=dry_run)
    st.success("Action evaluated!")
    st.json({
        "decision": {
            "outcome": res["decision"].outcome,
            "rule_id": res["decision"].rule_id,
            "reason": res["decision"].reason
        },
        "executed": res["executed"],
        "result": res["result"],
        "would_execute": res.get("would_execute", False)
    })

st.header("Audit Log")
col_log1, col_log2 = st.columns([9, 1])
with col_log2:
    if st.button("Refresh Log"):
        st.rerun()

entries = audit_log.all_entries()
if entries:
    df_log = pd.DataFrame(entries)
    # Reverse to show most recent first
    df_log = df_log.iloc[::-1]
    st.dataframe(df_log, use_container_width=True)
else:
    st.info("Log is empty.")
