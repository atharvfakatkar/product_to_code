"""State update functions for the Spec Generation Agent."""
from typing import Dict, Any

from ...core.state import AgentState


def update_spec(state: AgentState, spec: Dict[str, Any]) -> Dict[str, Any]:
    """Update the spec field in the AgentState and set approval status to PENDING.
    
    Args:
        state: Current AgentState
        spec: Spec dictionary to set
        
    Returns:
        Dictionary with updated spec and approval_status
    """
    return {
        "spec": spec,
        "approval_status": "PENDING",  # Spec must be approved before code generation
    }
