import pytest
import time
from unittest.mock import patch
from aegis.core.circuit_breaker import CircuitBreaker, CircuitState

def test_0_blocks():
    cb = CircuitBreaker()
    assert cb.is_allowed() is True
    assert cb.state == CircuitState.CLOSED

def test_2_blocks():
    cb = CircuitBreaker(threshold=3)
    cb.record_block()
    cb.record_block()
    
    assert cb.is_allowed() is True
    assert cb.state == CircuitState.CLOSED
    assert cb.block_count == 2

def test_3_blocks_open():
    cb = CircuitBreaker(threshold=3)
    cb.record_block()
    cb.record_block()
    cb.record_block()
    
    assert cb.is_allowed() is False
    assert cb.state == CircuitState.OPEN

def test_reset_after_timeout():
    cb = CircuitBreaker(threshold=3, timeout_seconds=1)
    cb.record_block()
    cb.record_block()
    cb.record_block()
    
    assert cb.state == CircuitState.OPEN
    assert cb.is_allowed() is False
    
    # Mock time to bypass timeout
    with patch("time.time", return_value=time.time() + 2):
        # The next check should reset it to HALF_OPEN
        assert cb.is_allowed() is True
        assert cb.state == CircuitState.HALF_OPEN
        assert cb.block_count == 0

def test_block_human_reject_combination():
    cb = CircuitBreaker(threshold=3)
    # block
    cb.record_block()
    # human reject is treated the same in phase 12
    cb.record_block()
    
    assert cb.block_count == 2
    assert cb.state == CircuitState.CLOSED

def test_record_success_resets_half_open():
    cb = CircuitBreaker(threshold=3, timeout_seconds=1)
    cb.record_block()
    cb.record_block()
    cb.record_block()
    
    with patch("time.time", return_value=time.time() + 2):
        assert cb.is_allowed() is True
        assert cb.state == CircuitState.HALF_OPEN
        
        cb.record_success()
        assert cb.state == CircuitState.CLOSED
        assert cb.block_count == 0

def test_record_block_when_open_is_noop():
    cb = CircuitBreaker(threshold=3)
    cb.record_block()
    cb.record_block()
    cb.record_block()
    assert cb.state == CircuitState.OPEN
    cb.record_block()
    assert cb.block_count == 3
