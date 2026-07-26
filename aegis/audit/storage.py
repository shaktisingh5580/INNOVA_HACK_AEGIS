from typing import Protocol, List
from aegis.models.audit import AuditRecord

class AuditStorageProtocol(Protocol):
    def store(self, record: AuditRecord) -> None:
        """Stores a single audit record."""
        ...
        
    def query(self, session_id: str) -> List[AuditRecord]:
        """Queries audit records by session_id."""
        ...
