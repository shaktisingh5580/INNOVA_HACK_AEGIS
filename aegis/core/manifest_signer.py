"""Manifest HMAC signing."""
import hmac
import hashlib
import time
from aegis.config import settings

def sign_manifest(topology_hash: str, frozen_at: float, expires_at: float) -> str:
    """
    Signs the manifest using HMAC-SHA256.
    
    @param topology_hash {str} The hash of the frozen graph topology.
    @param frozen_at {float} Timestamp when the graph was frozen.
    @param expires_at {float} Timestamp when the manifest expires.
    @returns {str} The HMAC signature.
    """
    secret = settings.hmac_secret_key.encode("utf-8")
    message = f"{topology_hash}|{frozen_at}|{expires_at}".encode("utf-8")
    signature = hmac.new(secret, message, hashlib.sha256).hexdigest()
    return f"hmac-sha256:{signature}"

def verify_manifest(topology_hash: str, frozen_at: float, expires_at: float, signature: str) -> bool:
    """
    Verifies the HMAC signature and expiration of a manifest.
    
    @param topology_hash {str} The hash of the frozen graph topology.
    @param frozen_at {float} Timestamp when the graph was frozen.
    @param expires_at {float} Timestamp when the manifest expires.
    @param signature {str} The HMAC signature to verify.
    @returns {bool} True if valid and unexpired, False otherwise.
    """
    if time.time() > expires_at:
        return False
        
    expected = sign_manifest(topology_hash, frozen_at, expires_at)
    return hmac.compare_digest(expected, signature)
