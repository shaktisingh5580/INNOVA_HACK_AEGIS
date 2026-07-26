from fastapi import APIRouter, HTTPException, Depends
from typing import List
from aegis.models.audit import AuditRecord
from aegis.core.pipeline import audit_storage
from aegis.session.store import SessionStore
from aegis.dependencies import get_session_store

router = APIRouter(prefix="/v1", tags=["audit"])

@router.get("/audit/{session_id}", response_model=List[AuditRecord])
async def get_audit(
    session_id: str,
    store: SessionStore = Depends(get_session_store)
):
    session = await store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    records = audit_storage.query(session_id)
    return records

@router.get("/audit/latest/all")
async def get_latest_audit_all():
    """Hackathon helper to just get the latest 5 audit events globally"""
    import os
    from aegis.models.audit import AuditRecord
    all_records = []
    
    filepath = getattr(audit_storage, "filepath", "audit_log.jsonl")
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    all_records.append(AuditRecord.model_validate_json(line))
                    
    # Sort by timestamp desc and take latest 5
    all_records.sort(key=lambda x: x.timestamp, reverse=True)
    return all_records[:5]
