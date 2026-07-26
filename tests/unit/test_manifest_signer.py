"""Tests for manifest signer."""
import pytest
import time
from pydantic import SecretStr
from aegis.core.manifest_signer import sign_manifest, verify_manifest
from aegis.config import settings

def test_sign_and_verify():
    topology_hash = "sha256:dummy"
    frozen_at = time.time()
    expires_at = frozen_at + 3600
    
    sig = sign_manifest(topology_hash, frozen_at, expires_at)
    assert sig.startswith("hmac-sha256:")
    
    is_valid = verify_manifest(topology_hash, frozen_at, expires_at, sig)
    assert is_valid is True

def test_verify_tampered():
    topology_hash = "sha256:dummy"
    frozen_at = time.time()
    expires_at = frozen_at + 3600
    
    sig = sign_manifest(topology_hash, frozen_at, expires_at)
    is_valid = verify_manifest("sha256:tampered", frozen_at, expires_at, sig)
    assert is_valid is False

def test_verify_expired():
    topology_hash = "sha256:dummy"
    frozen_at = time.time() - 3600
    expires_at = frozen_at + 10 # expired
    
    sig = sign_manifest(topology_hash, frozen_at, expires_at)
    is_valid = verify_manifest(topology_hash, frozen_at, expires_at, sig)
    assert is_valid is False

def test_different_key():
    topology_hash = "sha256:dummy"
    frozen_at = time.time()
    expires_at = frozen_at + 3600
    
    sig = sign_manifest(topology_hash, frozen_at, expires_at)
    
    old_key = settings.hmac_secret_key
    settings.hmac_secret_key = "different_secret_key"
    is_valid = verify_manifest(topology_hash, frozen_at, expires_at, sig)
    assert is_valid is False
    settings.hmac_secret_key = old_key
