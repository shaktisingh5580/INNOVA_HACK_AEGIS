"""FastAPI dependency injection providers."""
from typing import Generator
from fastapi import Request
from aegis.session.store import SessionStore
from aegis.session.store_memory import InMemorySessionStore

# Singleton memory store for the application lifecycle
_session_store = InMemorySessionStore()

def get_session_store() -> SessionStore:
    """
    Dependency provider for the session store.
    
    @returns {SessionStore} The configured session store instance.
    """
    return _session_store
