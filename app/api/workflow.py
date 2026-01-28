"""FastAPI endpoints for workflow execution and export."""
import uuid
from typing_extensions import Dict, Any

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..core.state import AgentState
from ..core.graph import workflow_graph
from ..agents.export.node import create_export_zip, generate_markdown_documentation


router = APIRouter(prefix="/workflow", tags=["workflow"])


class WorkflowRequest(BaseModel):
    """Request to start a workflow."""
    product_request: str = Field(..., description="Product request from the user")
    project_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Project ID")


class WorkflowResponse(BaseModel):
    """Response from workflow execution."""
    project_id: str
    status: str
    message: str
    state: Dict[str, Any]


@router.post("/start", response_model=WorkflowResponse, status_code=status.HTTP_200_OK)
async def start_workflow(request: WorkflowRequest) -> WorkflowResponse:
    """Start the complete Product-to-Code workflow.
    
    This endpoint:
    1. Initializes the AgentState
    2. Runs the complete LangGraph workflow
    3. Returns the final state with all artifacts
    """
    try:
        # Initialize state
        initial_state: AgentState = {
            "project_id": request.project_id,
            "user_request": request.product_request,
            "research_notes": None,
            "epics": [],
            "selected_epic_id": None,
            "stories": [],
            "selected_story_id": None,
            "spec": None,
            "code_files": {},
            "validation_report": None,
            "human_feedback": None,
            "approval_status": "PENDING",
        }
        
        # For automated flow, we'll auto-approve epics and specs
        # In production, you'd want to pause for human review
        
        # Run workflow with automated approvals for demo
        config = {"configurable": {"thread_id": request.project_id}}
        final_state = initial_state.copy()
        
        # Stream through workflow
        async for event in workflow_graph.astream(initial_state, config):
            # Merge all state updates
            for node_name, state_update in event.items():
                if state_update:
                    final_state.update(state_update)
                    
                    # Auto-approve and continue for automated flow
                    # After epic generation, auto-select first epic and approve
                    if node_name == "epic_gen" and final_state.get("epics"):
                        if not final_state.get("selected_epic_id"):
                            first_epic = final_state["epics"][0]
                            final_state["selected_epic_id"] = first_epic.get("id")
                        final_state["approval_status"] = "APPROVED"
                    
                    # After story generation, auto-select first story
                    if node_name == "story_gen" and final_state.get("stories"):
                        if not final_state.get("selected_story_id"):
                            first_story = final_state["stories"][0]
                            final_state["selected_story_id"] = first_story.get("id")
                    
                    # After spec generation, auto-approve
                    if node_name == "spec_gen" and final_state.get("spec"):
                        final_state["approval_status"] = "APPROVED"
        
        # If workflow stopped early, continue manually for automated flow
        # This handles cases where the graph waits for approval
        if final_state.get("epics") and not final_state.get("stories"):
            # Continue with story generation
            from ..agents.story.node import story_gen_node
            story_result = await story_gen_node(final_state)
            final_state.update(story_result)
            if final_state.get("stories") and not final_state.get("selected_story_id"):
                final_state["selected_story_id"] = final_state["stories"][0].get("id")
        
        if final_state.get("selected_story_id") and not final_state.get("spec"):
            # Continue with spec generation
            from ..agents.spec.node import spec_gen_node
            spec_result = await spec_gen_node(final_state)
            final_state.update(spec_result)
            final_state["approval_status"] = "APPROVED"
        
        if final_state.get("approval_status") == "APPROVED" and final_state.get("spec") and not final_state.get("code_files"):
            # Continue with code generation
            from ..agents.code.node import code_gen_node
            code_result = await code_gen_node(final_state)
            final_state.update(code_result)
        
        if final_state.get("code_files") and not final_state.get("validation_report"):
            # Continue with validation
            from ..agents.validation.node import validation_node
            validation_result = await validation_node(final_state, max_auto_fix_attempts=2)
            final_state.update(validation_result)
        
        return WorkflowResponse(
            project_id=request.project_id,
            status="completed",
            message="Workflow completed successfully",
            state=final_state,
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Workflow execution failed: {str(e)}"
        )




@router.post("/export/zip", response_class=StreamingResponse)
async def export_zip_from_state(state: AgentState) -> StreamingResponse:
    """Export zip file from provided state.
    
    This endpoint accepts the complete AgentState and generates a zip file
    containing all code files and documentation.
    """
    try:
        zip_bytes = create_export_zip(state)
        
        project_id = state.get("project_id", "unknown")
        
        return StreamingResponse(
            iter([zip_bytes]),
            media_type="application/zip",
            headers={
                "Content-Disposition": f"attachment; filename=project_{project_id}.zip"
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}"
        )


@router.post("/export/markdown")
async def export_markdown_from_state(state: AgentState) -> Dict[str, str]:
    """Export project documentation as Markdown from provided state.
    
    Returns:
        Dictionary with markdown content
    """
    try:
        md_content = generate_markdown_documentation(state)
        project_id = state.get("project_id", "unknown")
        
        return {
            "project_id": project_id,
            "format": "markdown",
            "content": md_content,
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Markdown export failed: {str(e)}"
        )
