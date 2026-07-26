import pytest
from aegis.core.executor import execute_tool, register_tool, clear_registry

@pytest.fixture(autouse=True)
def setup_teardown():
    clear_registry()
    yield
    clear_registry()

def test_execute_registered_tool():
    def dummy_tool(x, y):
        return x + y
        
    register_tool("add", dummy_tool)
    
    res = execute_tool("add", {"x": 2, "y": 3})
    assert res.success is True
    assert res.output == 5
    assert res.error is None

def test_execute_unregistered_tool():
    res = execute_tool("unknown_tool", {})
    assert res.success is False
    assert res.output is None
    assert "not found" in res.error

def test_execute_tool_exception():
    def failing_tool():
        raise ValueError("Something broke")
        
    register_tool("fail", failing_tool)
    
    res = execute_tool("fail", {})
    assert res.success is False
    assert "Something broke" in res.error
