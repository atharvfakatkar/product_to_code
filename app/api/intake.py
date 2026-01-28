from typing import Any

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models import Project, Run
from ..schemas import AgentStateSnapshot, IntakeRequest, IntakeResponse


router = APIRouter(prefix="/intake", tags=["intake"])


@router.post(
    "",
    response_model=IntakeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Start intake: create Project and initial AgentState snapshot",
)
async def start_intake(
    payload: IntakeRequest,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Create a new Project and initialize the first Run with an AgentState snapshot.

    This is the first touchpoint in the system when a user submits a raw product request.
    It aligns with the \"Intake\" step described in the backend technical specification.
    """
    # 1) Create the Project record
    project_name = payload.product_request[:80] or "Unnamed Project"
    project = Project(
        name=project_name,
        user_id=payload.user_id,
        raw_product_request=payload.product_request,
    )
    db.add(project)
    await db.flush()  # ensure project.id is available

    # 2) Initialize a minimal AgentState snapshot
    state = AgentStateSnapshot(
        project_id=str(project.id),
        user_request=payload.product_request,
    )

    # 3) Create the first Run tied to this Project
    run = Run(
        project_id=project.id,
        current_step="intake",
        state_snapshot=state.model_dump(),
    )
    db.add(run)
    await db.commit()
    await db.refresh(project)
    await db.refresh(run)

    return IntakeResponse(project=project, run=run)


