import pytest
from aegis.core.risk_classifier import is_irreversible

def test_classifier_send_email():
    assert is_irreversible("send_email") is True

def test_classifier_read_pdf():
    assert is_irreversible("read_pdf") is False

def test_classifier_custom_flag():
    assert is_irreversible("unknown_tool", explicit_flag=False) is False
    assert is_irreversible("read_pdf", explicit_flag=True) is True

def test_classifier_unknown_tool():
    assert is_irreversible("some_brand_new_tool") is True
