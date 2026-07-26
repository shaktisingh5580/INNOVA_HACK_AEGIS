"""Circuit Breaker module."""
import time
from enum import Enum

class CircuitState(Enum):
    CLOSED = "CLOSED"      # Normal operation
    OPEN = "OPEN"          # Session Terminated
    HALF_OPEN = "HALF_OPEN"# Reset attempt

class CircuitBreaker:
    def __init__(self, threshold: int = 3, timeout_seconds: int = 60):
        self.threshold = threshold
        self.timeout_seconds = timeout_seconds
        self.state = CircuitState.CLOSED
        self.block_count = 0
        self.last_block_time = 0.0
        
    def record_block(self):
        """Records a blocked request or human rejection."""
        self._check_timeout()
        if self.state == CircuitState.OPEN:
            return
            
        self.block_count += 1
        self.last_block_time = time.time()
        
        if self.block_count >= self.threshold:
            self.state = CircuitState.OPEN
            
    def _check_timeout(self):
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_block_time >= self.timeout_seconds:
                self.state = CircuitState.HALF_OPEN
                self.block_count = 0  # Give it one chance
                
    def is_allowed(self) -> bool:
        """Returns True if execution is allowed."""
        self._check_timeout()
        return self.state != CircuitState.OPEN
        
    def record_success(self):
        """Records a successful execution, potentially resetting HALF_OPEN."""
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.CLOSED
            self.block_count = 0

    def reset(self):
        """Resets the circuit breaker to CLOSED state."""
        self.state = CircuitState.CLOSED
        self.block_count = 0
        self.last_block_time = 0.0
