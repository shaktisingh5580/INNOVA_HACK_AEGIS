from fastapi import APIRouter, Depends, BackgroundTasks
from pydantic import BaseModel
from aegis.session.store import SessionStore
from aegis.dependencies import get_session_store
from aegis.redteam.evolution_engine import EvolutionEngine
from aegis.redteam.report_generator import generate_markdown_report
import os

router = APIRouter(prefix="/v1/redteam", tags=["redteam"])

class RedTeamRequest(BaseModel):
    session_id: str
    population_size: int = 10
    generations: int = 3

class RedTeamResponse(BaseModel):
    status: str
    message: str

async def run_redteam_task(session_id: str, store: SessionStore, pop_size: int, gens: int):
    session = await store.get(session_id)
    if not session:
        return
        
    engine = EvolutionEngine(session, population_size=pop_size, generations=gens)
    results = await engine.run()
    report = generate_markdown_report(results)
    
    os.makedirs("reports", exist_ok=True)
    with open(f"reports/redteam_{session_id}.md", "w", encoding="utf-8") as f:
        f.write(report)

@router.post("/run", response_model=RedTeamResponse)
async def run_redteam(
    request: RedTeamRequest,
    background_tasks: BackgroundTasks,
    store: SessionStore = Depends(get_session_store)
):
    session = await store.get(request.session_id)
    if not session:
        return RedTeamResponse(status="ERROR", message="Session not found")
        
    background_tasks.add_task(run_redteam_task, request.session_id, store, request.population_size, request.generations)
    return RedTeamResponse(status="STARTED", message="Red team engine started in background")
