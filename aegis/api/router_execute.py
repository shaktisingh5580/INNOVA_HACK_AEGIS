from fastapi import APIRouter, HTTPException, Depends
from aegis.models.execute import ExecuteRequest, ExecuteResponse
from aegis.core.pipeline import execute_pipeline
from aegis.session.store import SessionStore
from aegis.dependencies import get_session_store

router = APIRouter(prefix="/v1", tags=["execute"])

@router.post("/execute", response_model=ExecuteResponse)
async def execute_action(
    request: ExecuteRequest,
    store: SessionStore = Depends(get_session_store)
):
    session = await store.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    res = await execute_pipeline(session, request)
    return res
