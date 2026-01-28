from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class IntakeRequest(BaseModel):
    """Payload sent by the client to start the intake phase."""

    product_request: str = Field(..., description="Raw product request from the user")
    user_id: Optional[UUID] = Field(
        default=None,
        description="Optional user ID if the caller is authenticated and associated",
    )


class AgentStateSnapshot(BaseModel):
    """Minimal representation of the AgentState at intake time.

    This mirrors the spec but keeps everything optional so that other graph
    nodes can progressively fill it in.
    """

    project_id: str
    user_request: str
    research_notes: Optional[str] = None
    epics: list[Dict[str, Any]] = []
    selected_epic_id: Optional[str] = None
    stories: list[Dict[str, Any]] = []
    selected_story_id: Optional[str] = None
    spec: Optional[Dict[str, Any]] = None
    code_files: Dict[str, str] = {}
    validation_report: Optional[Dict[str, Any]] = None
    human_feedback: Optional[str] = None
    approval_status: str = "PENDING"


class ProjectOut(BaseModel):
    id: UUID
    name: str
    status: str
    created_at: datetime
    raw_product_request: str

    class Config:
        from_attributes = True


class RunOut(BaseModel):
    id: UUID
    project_id: UUID
    status: str
    current_step: Optional[str]
    created_at: datetime
    state_snapshot: Dict[str, Any]

    class Config:
        from_attributes = True


class IntakeResponse(BaseModel):
    """Response returned after the intake step completes."""

    project: ProjectOut
    run: RunOut
    # This is where a LangGraph thread ID or similar handle would be surfaced.
    message: str = "Intake initialized. Project and initial state created."


