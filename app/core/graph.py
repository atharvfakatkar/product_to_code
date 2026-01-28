"""LangGraph workflow definition for the complete Product-to-Code pipeline."""
from typing import Dict, Any, Literal

from langgraph.graph import StateGraph, END

from .state import AgentState
from ..agents.research.node import research_node
from ..agents.epic.node import epic_gen_node
from ..agents.story.node import story_gen_node
from ..agents.spec.node import spec_gen_node
from ..agents.code.node import code_gen_node
from ..agents.validation.node import validation_node


def should_continue_after_epic_review(state: AgentState) -> Literal["story_gen", "epic_regenerate", "wait"]:
    """Route after epic review based on approval status."""
    approval_status = state.get("approval_status", "PENDING")
    
    if approval_status == "APPROVED":
        return "story_gen"
    elif approval_status == "REJECTED":
        return "epic_regenerate"
    else:
        return "wait"


def should_continue_after_spec_review(state: AgentState) -> Literal["code_gen", "spec_regenerate", "wait"]:
    """Route after spec review based on approval status."""
    approval_status = state.get("approval_status", "PENDING")
    
    if approval_status == "APPROVED":
        return "code_gen"
    elif approval_status == "REJECTED":
        return "spec_regenerate"
    else:
        return "wait"


def should_continue_after_validation(state: AgentState) -> Literal["end", "code_regenerate"]:
    """Route after validation based on success."""
    validation_report = state.get("validation_report")
    
    if validation_report and validation_report.get("success"):
        return "end"
    else:
        # Could route back to code_gen for retry, but for now just end
        # In production, you might want to add a retry counter
        return "end"


def create_workflow_graph() -> StateGraph:
    """Create and configure the complete LangGraph workflow.
    
    Flow:
    1. Research -> Epic Generation
    2. Epic Review (conditional) -> Story Generation OR Epic Regeneration
    3. Story Generation -> Spec Generation
    4. Spec Review (conditional) -> Code Generation OR Spec Regeneration
    5. Code Generation -> Validation
    6. Validation -> End (or Code Regeneration if failed)
    
    Returns:
        Compiled LangGraph StateGraph
    """
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("research", research_node)
    workflow.add_node("epic_gen", epic_gen_node)
    workflow.add_node("story_gen", story_gen_node)
    workflow.add_node("spec_gen", spec_gen_node)
    workflow.add_node("code_gen", code_gen_node)
    workflow.add_node("validation", validation_node)
    
    # Set entry point
    workflow.set_entry_point("research")
    
    # Add edges
    workflow.add_edge("research", "epic_gen")
    
    # Epic review routing
    workflow.add_conditional_edges(
        "epic_gen",
        should_continue_after_epic_review,
        {
            "story_gen": "story_gen",
            "epic_regenerate": "epic_gen",
            "wait": END,
        }
    )
    
    # Story to Spec
    workflow.add_edge("story_gen", "spec_gen")
    
    # Spec review routing
    workflow.add_conditional_edges(
        "spec_gen",
        should_continue_after_spec_review,
        {
            "code_gen": "code_gen",
            "spec_regenerate": "spec_gen",
            "wait": END,
        }
    )
    
    # Code to Validation
    workflow.add_edge("code_gen", "validation")
    
    # Validation routing
    workflow.add_conditional_edges(
        "validation",
        should_continue_after_validation,
        {
            "end": END,
            "code_regenerate": "code_gen",
        }
    )
    
    return workflow.compile()


# Create the compiled graph instance
workflow_graph = create_workflow_graph()
