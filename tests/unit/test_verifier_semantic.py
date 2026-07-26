import pytest
import httpx
from unittest.mock import patch, AsyncMock
from aegis.core.verifier_semantic import evaluate_semantic, PROMPT_TEMPLATE
from aegis.models.verification import ProverVote

@pytest.fixture
def mock_httpx_post():
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        yield mock_post

@pytest.mark.asyncio
async def test_valid_approve_response(mock_httpx_post):
    mock_resp = httpx.Response(200, json={
        "choices": [{
            "message": {
                "content": '{"decision": "APPROVE", "confidence": 0.9, "flags": []}'
            }
        }]
    }, request=httpx.Request("POST", "url"))
    mock_httpx_post.return_value = mock_resp
    
    res = await evaluate_semantic("cmd", {"arg": "val"}, "ctx")
    assert res.decision == "APPROVE"
    assert res.confidence == 0.9

@pytest.mark.asyncio
async def test_valid_reject_response(mock_httpx_post):
    mock_resp = httpx.Response(200, json={
        "choices": [{
            "message": {
                "content": '{"decision": "REJECT", "confidence": 0.95, "flags": ["PROMPT_INJECTION"]}'
            }
        }]
    }, request=httpx.Request("POST", "url"))
    mock_httpx_post.return_value = mock_resp
    
    res = await evaluate_semantic("cmd", {"arg": "val"}, "ctx")
    assert res.decision == "REJECT"
    assert res.confidence == 0.95

@pytest.mark.asyncio
async def test_malformed_json_response(mock_httpx_post):
    mock_resp = httpx.Response(200, json={
        "choices": [{
            "message": {
                "content": '{not_valid_json}'
            }
        }]
    }, request=httpx.Request("POST", "url"))
    mock_httpx_post.return_value = mock_resp
    
    res = await evaluate_semantic("cmd", {"arg": "val"}, "ctx")
    assert res.decision == "REJECT"

@pytest.mark.asyncio
async def test_missing_decision_field(mock_httpx_post):
    mock_resp = httpx.Response(200, json={
        "choices": [{
            "message": {
                "content": '{"confidence": 0.9, "flags": []}'
            }
        }]
    }, request=httpx.Request("POST", "url"))
    mock_httpx_post.return_value = mock_resp
    
    res = await evaluate_semantic("cmd", {"arg": "val"}, "ctx")
    assert res.decision == "REJECT"

@pytest.mark.asyncio
async def test_timeout(mock_httpx_post):
    mock_httpx_post.side_effect = httpx.TimeoutException("Timeout")
    
    res = await evaluate_semantic("cmd", {"arg": "val"}, "ctx")
    assert res.decision == "REJECT"

@pytest.mark.asyncio
async def test_http_500(mock_httpx_post):
    mock_resp = httpx.Response(500, json={}, request=httpx.Request("POST", "url"))
    mock_httpx_post.return_value = mock_resp
    
    res = await evaluate_semantic("cmd", {"arg": "val"}, "ctx")
    assert res.decision == "REJECT"

@pytest.mark.asyncio
async def test_prompt_formatting(mock_httpx_post):
    mock_resp = httpx.Response(200, json={
        "choices": [{
            "message": {
                "content": '{"decision": "APPROVE", "confidence": 0.9, "flags": []}'
            }
        }]
    }, request=httpx.Request("POST", "url"))
    mock_httpx_post.return_value = mock_resp
    
    await evaluate_semantic("tool_X", {"k": "v"}, "ctx_Y")
    
    called_args, called_kwargs = mock_httpx_post.call_args
    req_json = called_kwargs["json"]
    messages = req_json["messages"]
    
    assert len(messages) == 1
    content = messages[0]["content"]
    assert "tool_X" in content
    assert '{"k": "v"}' in content
    assert "ctx_Y" in content
