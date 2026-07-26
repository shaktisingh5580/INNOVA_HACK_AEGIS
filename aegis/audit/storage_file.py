import os
from typing import List
from aegis.models.audit import AuditRecord
from aegis.audit.storage import AuditStorageProtocol

class FileAuditStorage(AuditStorageProtocol):
    def __init__(self, filepath: str = "audit_log.jsonl"):
        self.filepath = filepath
        
    def store(self, record: AuditRecord) -> None:
        """Stores a record in append-only mode."""
        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write(record.model_dump_json() + "\n")
            
    def query(self, session_id: str) -> List[AuditRecord]:
        """Reads records filtering by session_id."""
        records = []
        if not os.path.exists(self.filepath):
            return records
            
        with open(self.filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                record = AuditRecord.model_validate_json(line)
                if record.session_id == session_id:
                    records.append(record)
        return records
