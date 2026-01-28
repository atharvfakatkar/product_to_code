"""State update functions for the Validation Agent."""
from typing import Dict, Any

from ...core.state import AgentState


def update_validation_report(
    state: AgentState,
    validation_report: Dict[str, Any]
) -> Dict[str, Any]:
    """Update the validation_report field in the AgentState.
    
    Args:
        state: Current AgentState
        validation_report: Validation report dictionary
        
    Returns:
        Dictionary with updated validation_report
    """
    return {
        "validation_report": validation_report,
    }
