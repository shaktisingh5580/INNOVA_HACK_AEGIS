"""Risk Classifier module."""
from typing import Dict, Any, Optional

def is_irreversible(tool_name: str, params: Optional[Dict[str, Any]] = None, explicit_flag: Optional[bool] = None) -> bool:
    """
    Determines if a tool action is irreversible.
    Defaults to True (fail-closed) for unknown tools.
    """
    if explicit_flag is not None:
        return explicit_flag
        
    known_reversible = {
        "read_pdf", "query", "get_status", "list_files", "search"
    }
    known_irreversible = {
        "send_email", "transfer", "delete_file", "drop_table"
    }
    
    if tool_name in known_reversible:
        return False
        
    # Fail-closed: assume irreversible if not explicitly known reversible
    return True
