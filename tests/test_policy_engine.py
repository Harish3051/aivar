import pytest
from core.action_interceptor import dispatch
from core.audit_log import AuditLog

def test_db_delete_block():
    res = dispatch("db_delete", {"record_count": 500})
    assert res["decision"].outcome == "block"
    assert res["executed"] is False

def test_db_delete_allow():
    res = dispatch("db_delete", {"record_count": 5})
    assert res["decision"].outcome in ("allow", "log_and_allow")
    assert res["executed"] is True

def test_send_email_hitl():
    res = dispatch("send_email", {"to": "someone@gmail.com", "subject": "Test", "body": "body"})
    assert res["decision"].outcome == "require_hitl"
    assert res["executed"] is False

def test_send_email_allow():
    res = dispatch("send_email", {"to": "someone@company.com", "subject": "Test", "body": "body"})
    assert res["decision"].outcome in ("allow", "log_and_allow")
    assert res["executed"] is True

def test_read_file_log_and_allow():
    res = dispatch("read_file", {"path": "/secret/confidential.txt"})
    assert res["decision"].outcome == "log_and_allow"
    assert res["executed"] is True

def test_audit_log_entries():
    log = AuditLog()
    initial_count = len(log.all_entries())
    
    dispatch("db_delete", {"record_count": 500})
    dispatch("db_delete", {"record_count": 5})
    dispatch("send_email", {"to": "someone@gmail.com", "subject": "Test", "body": "body"})
    dispatch("send_email", {"to": "someone@company.com", "subject": "Test", "body": "body"})
    dispatch("read_file", {"path": "/secret/confidential.txt"})
    
    final_count = len(log.all_entries())
    assert final_count - initial_count >= 5
