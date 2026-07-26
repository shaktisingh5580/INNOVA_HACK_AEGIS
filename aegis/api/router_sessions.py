"""Sessions API endpoints."""
import time
import uuid
from typing import Any, Dict
from fastapi import APIRouter, HTTPException, Depends

from aegis.models.session import SessionCreate, SessionResponse, SessionState
from aegis.models.manifest import ToolDeclaration, ToolManifest, ManifestSignature
from aegis.core.intent_extractor import extract_intent
from aegis.core.graph_builder import build_execution_graph
from aegis.core.plan_validator import validate_plan_alignment
from aegis.core.graph_freezer import freeze_graph
from aegis.core.manifest_signer import sign_manifest
from aegis.session.store import SessionStore
from aegis.dependencies import get_session_store

router = APIRouter(prefix="/v1/sessions", tags=["sessions"])

@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    request: SessionCreate,
    store: SessionStore = Depends(get_session_store)
) -> SessionResponse:
    """
    Creates a new session, orchestrating intent extraction, graph building, and freezing.
    
    @param request {SessionCreate} The session creation payload.
    @param store {SessionStore} The injected session store.
    @returns {SessionResponse} The created session details.
    """
    try:
        intent = extract_intent(request.user_intent)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    try:
        tool_decls = [ToolDeclaration(**t) for t in request.tools]
        graph = build_execution_graph(tool_decls)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
        
    if not validate_plan_alignment(tool_decls, intent):
        raise HTTPException(status_code=400, detail="Plan contains forbidden or unauthorized actions based on intent")
        
    topology_hash = freeze_graph(graph)
    frozen_at = time.time()
    expires_at = frozen_at + request.ttl_seconds
    
    signature = sign_manifest(topology_hash, frozen_at, expires_at)
    
    manifest = ToolManifest(
        tools=tool_decls,
        signature_data=ManifestSignature(
            topology_hash=topology_hash,
            signature=signature,
            frozen_at=frozen_at,
            expires_at=expires_at
        )
    )
    
    from aegis.core.pipeline import circuit_breaker
    circuit_breaker.reset()

    session_id = f"sess_{uuid.uuid4().hex}"
    session_state = SessionState(
        session_id=session_id,
        intent=intent,
        manifest=manifest,
        graph=graph,
        policies=request.policies
    )
    
    await store.create(session_state)
    
    return SessionResponse(
        session_id=session_id,
        intent=intent,
        manifest=manifest,
        graph=graph
    )
