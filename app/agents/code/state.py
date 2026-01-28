"""State update functions for the Code Generation Agent."""
from typing import Dict, Any

from ...core.state import AgentState
from .schema import CodeGenerationOutput


def update_code_files(
    state: AgentState,
    code_files: Dict[str, str],
    code_output: CodeGenerationOutput
) -> Dict[str, Any]:
    """Update the code_files field in the AgentState.
    
    Args:
        state: Current AgentState
        code_files: Dictionary mapping file paths to content
        code_output: Complete code generation output with metadata
        
    Returns:
        Dictionary with updated code_files
    """
    return {
        "code_files": code_files,
    }
