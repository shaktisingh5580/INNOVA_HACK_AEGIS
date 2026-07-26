"""Saga Manager module for compensating transactions."""
from typing import List, Callable, Dict, Any
import logging

logger = logging.getLogger(__name__)

class SagaStep:
    def __init__(self, forward_action: str, compensate_func: Callable, compensate_params: Dict[str, Any]):
        self.forward_action = forward_action
        self.compensate_func = compensate_func
        self.compensate_params = compensate_params

class SagaManager:
    def __init__(self):
        self.stack: List[SagaStep] = []
        
    def push(self, forward_action: str, compensate_func: Callable, compensate_params: Dict[str, Any]):
        """Pushes a new compensating action to the stack."""
        self.stack.append(SagaStep(forward_action, compensate_func, compensate_params))
        
    def unwind(self, count: int = -1):
        """
        Unwinds the stack by executing compensating transactions in reverse order.
        If count is -1, unwinds everything.
        """
        if count == -1:
            count = len(self.stack)
            
        unwound = 0
        while self.stack and unwound < count:
            step = self.stack.pop()
            try:
                step.compensate_func(**step.compensate_params)
            except Exception as e:
                logger.error(f"Error unwinding {step.forward_action}: {e}")
                # We continue unwinding even if one compensating action fails
            unwound += 1
            
    def clear(self):
        """Clears the saga stack without unwinding."""
        self.stack.clear()
