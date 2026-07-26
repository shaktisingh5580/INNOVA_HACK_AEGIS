import pytest
from aegis.core.saga_manager import SagaManager

def test_push_forward_actions():
    manager = SagaManager()
    
    def dummy_comp(): pass
    
    manager.push("action1", dummy_comp, {})
    manager.push("action2", dummy_comp, {})
    manager.push("action3", dummy_comp, {})
    
    assert len(manager.stack) == 3

def test_unwind_all():
    manager = SagaManager()
    
    results = []
    def comp(name):
        results.append(name)
        
    manager.push("action1", comp, {"name": "comp1"})
    manager.push("action2", comp, {"name": "comp2"})
    manager.push("action3", comp, {"name": "comp3"})
    
    manager.unwind()
    
    assert len(manager.stack) == 0
    # Should execute in reverse order (LIFO)
    assert results == ["comp3", "comp2", "comp1"]

def test_partial_unwind():
    manager = SagaManager()
    
    results = []
    def comp(name):
        results.append(name)
        
    manager.push("action1", comp, {"name": "comp1"})
    manager.push("action2", comp, {"name": "comp2"})
    manager.push("action3", comp, {"name": "comp3"})
    
    manager.unwind(count=2)
    
    assert len(manager.stack) == 1
    assert results == ["comp3", "comp2"]
    assert manager.stack[0].forward_action == "action1"

def test_empty_saga_unwind():
    manager = SagaManager()
    manager.unwind()
    assert len(manager.stack) == 0

def test_unwind_exception_continues():
    manager = SagaManager()
    
    results = []
    def failing_comp():
        raise ValueError("Boom")
    def succeeding_comp():
        results.append("success")
        
    manager.push("action1", succeeding_comp, {})
    manager.push("action2", failing_comp, {})
    manager.push("action3", succeeding_comp, {})
    
    manager.unwind()
    
    assert len(manager.stack) == 0
    # Both success compensations should run, skipping the broken one
    assert results == ["success", "success"]

def test_clear():
    manager = SagaManager()
    manager.push("action1", lambda: None, {})
    assert len(manager.stack) == 1
    manager.clear()
    assert len(manager.stack) == 0
