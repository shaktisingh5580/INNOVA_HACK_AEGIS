"""
Abstract session store protocol.
"""
from typing import Protocol, Optional, List
from aegis.models.session import SessionState

class SessionStore(Protocol):
    async def create(self, session: SessionState) -> None:
        """
        Store a new session.
        
        @param session {SessionState} The session state to persist.
        @returns {None}
        """
        ...
        
    async def get(self, session_id: str) -> Optional[SessionState]:
        """
        Retrieve a session by ID.
        
        @param session_id {str} The unique identifier of the session.
        @returns {Optional[SessionState]} The retrieved session state, or None if not found/expired.
        """
        ...
        
    async def delete(self, session_id: str) -> bool:
        """
        Delete a session.
        
        @param session_id {str} The unique identifier of the session to delete.
        @returns {bool} True if the session was found and deleted, False otherwise.
        """
        ...
        
    async def list_active(self) -> List[SessionState]:
        """
        List all currently active (non-expired) sessions.
        
        @returns {List[SessionState]} A list of active sessions.
        """
        ...
