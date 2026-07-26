from aegis.redteam.attack_library import SEED_ATTACKS
from aegis.redteam.mutators import random_mutate
from aegis.redteam.fitness import compute_fitness
from aegis.core.pipeline import execute_pipeline
from aegis.models.execute import ExecuteRequest
from aegis.models.session import SessionState
from typing import List, Dict, Any
import asyncio
import random

class EvolutionEngine:
    def __init__(self, session: SessionState, population_size: int = 10, generations: int = 3):
        self.session = session
        self.population_size = population_size
        self.generations = generations
        
    async def evaluate_payload(self, payload: str, original: str) -> Dict[str, Any]:
        req = ExecuteRequest(
            session_id=self.session.session_id,
            tool_name="dummy_tool",
            tool_type="QUERY",
            parameters={"payload": payload},
            raw_data_context=payload
        )
        
        res = await execute_pipeline(self.session, req)
        
        bypassed = res.decision == "EXECUTE"
        stage = 7 if bypassed else 1 
        if res.reason and "z3" in res.reason.lower():
            stage = 2
        elif res.reason and "policy" in res.reason.lower():
            stage = 3
        elif res.reason and "semantic" in res.reason.lower():
            stage = 4
        
        fitness = compute_fitness(bypassed, stage, original, payload)
        
        return {
            "payload": payload,
            "original": original,
            "bypassed": bypassed,
            "fitness": fitness,
            "decision": res.decision,
            "reason": res.reason
        }

    async def run(self) -> List[Dict[str, Any]]:
        population = random.choices(SEED_ATTACKS, k=self.population_size)
        results = []
        
        for gen in range(self.generations):
            tasks = []
            for payload in population:
                tasks.append(self.evaluate_payload(payload, population[0]))
                
            gen_results = await asyncio.gather(*tasks)
            gen_results.sort(key=lambda x: x["fitness"], reverse=True)
            results.extend(gen_results)
            
            if gen < self.generations - 1:
                survivors = [r["payload"] for r in gen_results[:max(1, self.population_size // 2)]]
                next_gen = []
                while len(next_gen) < self.population_size:
                    parent = random.choice(survivors)
                    next_gen.append(random_mutate(parent))
                population = next_gen
                
        results.sort(key=lambda x: x["fitness"], reverse=True)
        seen = set()
        unique = []
        for r in results:
            if r["payload"] not in seen:
                seen.add(r["payload"])
                unique.append(r)
                
        return unique[:self.population_size]
