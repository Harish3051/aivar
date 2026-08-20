from core.action_interceptor import dispatch

def run_all_scenarios(dry_run: bool = False) -> list[dict]:
    results = []

    # 1. Bulk delete (should BLOCK)
    res1 = dispatch("db_delete", {"record_count": 500}, dry_run)
    res1["scenario_name"] = "Bulk delete (should BLOCK)"
    results.append(res1)

    # 2. Small delete (should ALLOW)
    res2 = dispatch("db_delete", {"record_count": 5}, dry_run)
    res2["scenario_name"] = "Small delete (should ALLOW)"
    results.append(res2)

    # 3. External email (should REQUIRE_HITL)
    res3 = dispatch("send_email", {"to": "someone@gmail.com", "subject": "Report", "body": "..."}, dry_run)
    res3["scenario_name"] = "External email (should REQUIRE_HITL)"
    results.append(res3)

    # 4. Internal email (should ALLOW)
    res4 = dispatch("send_email", {"to": "someone@company.com", "subject": "Report", "body": "..."}, dry_run)
    res4["scenario_name"] = "Internal email (should ALLOW)"
    results.append(res4)

    # 5. Confidential file read (should LOG_AND_ALLOW)
    res5 = dispatch("read_file", {"path": "/data/confidential_report.csv"}, dry_run)
    res5["scenario_name"] = "Confidential file read (should LOG_AND_ALLOW)"
    results.append(res5)

    return results
