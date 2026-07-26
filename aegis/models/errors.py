"""
Exceptions and Errors for AEGIS
"""
class AegisError(Exception):
    """Base exception for AEGIS"""
    pass

class BlockedError(AegisError):
    """Raised when an action is blocked by a security gate"""
    pass

class DriftError(AegisError):
    """Raised when goal drift is detected"""
    pass

class ManifestError(AegisError):
    """Raised when there is an issue with the tool manifest (e.g. tampered)"""
    pass
