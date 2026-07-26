import uuid
import datetime
from typing import Optional
from aegis.models.audit import AuditRecord
from aegis.audit.storage import AuditStorageProtocol

class AuditLogger:
    def __init__(self, storage: AuditStorageProtocol):
        self.storage = storage
        
    def log(
        self,
        session_id: str,
        tool: str,
        decision: str,
        risk_score: float,
        stage_reached: str,
        latency_ms: float
    ) -> AuditRecord:
        """Creates a record, saves it to storage, and returns it."""
        record = AuditRecord(
            audit_id=str(uuid.uuid4()),
            timestamp=datetime.datetime.utcnow().isoformat() + "Z",
            session_id=session_id,
            tool=tool,
            decision=decision,
            risk_score=risk_score,
            stage_reached=stage_reached,
            latency_ms=latency_ms
        )
        self.storage.store(record)
        return record
