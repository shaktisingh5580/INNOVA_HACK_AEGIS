"""Tests for intent extractor."""
import pytest
from aegis.core.intent_extractor import extract_intent
from aegis.models.intent import IntentInvariant

def test_extract_summarize_and_email():
    prompt = "Summarize Q3 report and email to finance@co.com"
    result = extract_intent(prompt)
    
    assert isinstance(result, IntentInvariant)
    assert "SUMMARIZE" in result.action_types
    assert "SEND_EMAIL" in result.action_types
    assert "report" in result.target_entities
    assert result.parameter_bounds.get("email_recipients") == ["finance@co.com"]
    assert result.parameter_bounds.get("domain_whitelist") == ["co.com"]
    assert "DELETE" in result.forbidden_actions

def test_extract_read_pdf():
    prompt = "Read the PDF file."
    result = extract_intent(prompt)
    
    assert "READ" in result.action_types
    assert "pdf" in result.target_entities
    assert "SEND_EMAIL" in result.forbidden_actions
    assert "TRANSFER" in result.forbidden_actions
    
def test_empty_prompt():
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        extract_intent("")
        
def test_unknown_action():
    prompt = "Do something random"
    result = extract_intent(prompt)
    
    assert "UNKNOWN" in result.action_types
    assert "DELETE" in result.forbidden_actions
