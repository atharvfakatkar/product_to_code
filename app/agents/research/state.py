"""State update functions for the Research Agent."""
from typing import Dict, Any

from ...core.state import AgentState


def update_research_notes(state: AgentState, research_notes: str) -> Dict[str, Any]:
    """Update the research_notes field in the AgentState.
    
    Args:
        state: Current AgentState
        research_notes: The synthesized research notes string
        
    Returns:
        Dictionary with updated research_notes field
    """
    return {
        "research_notes": research_notes,
    }

