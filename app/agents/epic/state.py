"""State update functions for the Epic Generation Agent."""
from typing import Dict, Any, List

from ...core.state import AgentState


def update_epics(state: AgentState, epics: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Update the epics field in the AgentState.
    
    Args:
        state: Current AgentState
        epics: List of epic dictionaries to set
        
    Returns:
        Dictionary with updated epics field
    """
    return {
        "epics": epics,
    }


def update_epics_with_mermaid(
    state: AgentState,
    epics: List[Dict[str, Any]],
    mermaid_diagram: str,
) -> Dict[str, Any]:
    """Update epics and store mermaid diagram in the first epic or as metadata.
    
    Args:
        state: Current AgentState
        epics: List of epic dictionaries
        mermaid_diagram: Mermaid diagram code
        
    Returns:
        Dictionary with updated epics (with mermaid diagram included)
    """
    # Add mermaid diagram to epics metadata (store in first epic or as separate field)
    # For now, we'll add it as a metadata field in each epic
    epics_with_diagram = []
    for epic in epics:
        epic_copy = epic.copy()
        epic_copy["_mermaid_diagram"] = mermaid_diagram
        epics_with_diagram.append(epic_copy)
    
    return {
        "epics": epics_with_diagram,
    }

