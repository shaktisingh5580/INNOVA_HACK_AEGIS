"""
In-memory implementation of SessionStore.
"""
from typing import Dict, Optional, List
import time
from aegis.models.session import SessionState

class InMemorySessionStore:
    def __init__(self) -> None:
        self._store: Dict[str, SessionState] = {}
        
    async def create(self, session: SessionState) -> None:
        """
        Store a new session in memory.
        
        @param session {SessionState} The session state to persist.
        @returns {None}
        """
        self._store[session.session_id] = session
        
    async def get(self, session_id: str) -> Optional[SessionState]:
        """
        Retrieve a session by ID.
        
        @param session_id {str} The unique identifier of the session.
        @returns {Optional[SessionState]} The retrieved session state, or None if not found/expired.
        """
        session = self._store.get(session_id)
        if session:
            # Check expiration
            if time.time() > session.manifest.signature_data.expires_at:
                await self.delete(session_id)
                return None
        return session
        
    async def delete(self, session_id: str) -> bool:
        """
        Delete a session from memory.
        
        @param session_id {str} The unique identifier of the session.
        @returns {bool} True if found and deleted, False otherwise.
        """
        if session_id in self._store:
            del self._store[session_id]
            return True
        return False
        
    async def list_active(self) -> List[SessionState]:
        """
        List all currently active (non-expired) sessions in memory.
        
        @returns {List[SessionState]} A list of active sessions.
        """
        current_time = time.time()
        active = []
        expired = []
        for sid, session in self._store.items():
            if current_time <= session.manifest.signature_data.expires_at:
                active.append(session)
            else:
                expired.append(sid)
        
        # Cleanup expired
        for sid in expired:
            del self._store[sid]
            
        return active
