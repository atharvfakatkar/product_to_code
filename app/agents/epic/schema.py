"""Pydantic schemas for Epic structure."""
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class Epic(BaseModel):
    """Epic structure as specified in guide.md section 6.1, expanded with additional fields."""

    id: str = Field(..., description="Unique identifier for the epic (e.g., 'EPIC-001')")
    title: str = Field(..., description="Short, descriptive title of the epic")
    goal: str = Field(..., description="High-level goal or objective this epic achieves")
    
    priority: Literal["P0", "P1", "P2"] = Field(
        ..., description="Priority level: P0 (critical), P1 (high), P2 (medium)"
    )
    priority_reasoning: str = Field(
        ..., description="Explanation for why this priority was assigned"
    )
    
    dependencies: List[str] = Field(
        default_factory=list,
        description="List of epic IDs that this epic depends on"
    )
    
    in_scope: List[str] = Field(
        default_factory=list,
        description="List of features/capabilities that are in-scope for this epic"
    )
    out_of_scope: List[str] = Field(
        default_factory=list,
        description="List of features/capabilities explicitly out-of-scope for this epic"
    )
    
    risks: List[str] = Field(
        default_factory=list,
        description="Potential risks or challenges for this epic"
    )
    assumptions: List[str] = Field(
        default_factory=list,
        description="Assumptions made when defining this epic"
    )
    open_questions: List[str] = Field(
        default_factory=list,
        description="Open questions that need to be resolved"
    )
    
    success_metrics: List[str] = Field(
        default_factory=list,
        description="High-level success metrics or KPIs for this epic"
    )
    acceptance_signals: List[str] = Field(
        default_factory=list,
        description="Acceptance signals that indicate epic completion"
    )


class EpicGenerationOutput(BaseModel):
    """Output structure for epic generation."""

    epics: List[Epic] = Field(
        ..., description="List of generated epics"
    )
    mermaid_diagram: str = Field(
        ...,
        description="Mermaid flowchart diagram showing epic dependencies"
    )
    summary: str = Field(
        ...,
        description="Brief summary of the epic breakdown and prioritization rationale"
    )

