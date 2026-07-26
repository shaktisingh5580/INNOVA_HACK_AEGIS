import pytest
import os
import tempfile
from aegis.audit.logger import AuditLogger
from aegis.audit.storage_file import FileAuditStorage

@pytest.fixture
def temp_audit_file():
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    yield path
    os.remove(path)

def test_create_record_from_result(temp_audit_file):
    storage = FileAuditStorage(temp_audit_file)
    logger = AuditLogger(storage)
    
    record = logger.log(
        session_id="session-123",
        tool="test_tool",
        decision="EXECUTE",
        risk_score=0.1,
        stage_reached="GATE",
        latency_ms=50.0
    )
    
    assert record.session_id == "session-123"
    assert record.tool == "test_tool"
    assert record.decision == "EXECUTE"
    assert record.risk_score == 0.1
    assert record.stage_reached == "GATE"
    assert record.audit_id is not None
    assert record.timestamp is not None

def test_write_and_read_file_store(temp_audit_file):
    storage = FileAuditStorage(temp_audit_file)
    logger = AuditLogger(storage)
    
    logger.log("s1", "tool1", "EXECUTE", 0.0, "stage1", 10.0)
    
    # Read from file store
    records = storage.query("s1")
    assert len(records) == 1
    assert records[0].session_id == "s1"
    assert records[0].tool == "tool1"

def test_query_by_session_id(temp_audit_file):
    storage = FileAuditStorage(temp_audit_file)
    logger = AuditLogger(storage)
    
    logger.log("s1", "tool1", "EXECUTE", 0.0, "stage1", 10.0)
    logger.log("s2", "tool2", "BLOCK", 1.0, "stage2", 20.0)
    logger.log("s1", "tool3", "HUMAN_REVIEW", 0.5, "stage3", 30.0)
    
    # Query for s1 should return 2 records
    s1_records = storage.query("s1")
    assert len(s1_records) == 2
    assert s1_records[0].tool == "tool1"
    assert s1_records[1].tool == "tool3"
    
    # Query for s2 should return 1 record
    s2_records = storage.query("s2")
    assert len(s2_records) == 1
    assert s2_records[0].tool == "tool2"

def test_file_store_append_only(temp_audit_file):
    storage = FileAuditStorage(temp_audit_file)
    
    logger1 = AuditLogger(storage)
    logger1.log("s1", "tool1", "EXECUTE", 0.0, "stage1", 10.0)
    
    # Simulate new process loading same file
    storage2 = FileAuditStorage(temp_audit_file)
    logger2 = AuditLogger(storage2)
    logger2.log("s2", "tool2", "BLOCK", 1.0, "stage2", 20.0)
    
    records = storage.query("s1") + storage.query("s2")
    assert len(records) == 2

def test_query_nonexistent_file():
    storage = FileAuditStorage("does_not_exist.jsonl")
    assert storage.query("s1") == []

def test_query_empty_lines_ignored(temp_audit_file):
    storage = FileAuditStorage(temp_audit_file)
    with open(temp_audit_file, "w") as f:
        f.write("\n\n")
    assert storage.query("s1") == []
