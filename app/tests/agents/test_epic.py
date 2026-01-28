"""Unit tests for the Epic Generation Agent."""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.agents.epic.node import epic_gen_node
from app.core.state import AgentState


@pytest.fixture
def sample_state_with_research() -> AgentState:
    """Create a sample AgentState with research notes."""
    return {
        "project_id": "test-project-123",
        "user_request": "I want a ride-sharing app for dog walkers",
        "research_notes": "Market analysis: Competitors include Rover, Wag. Technical: Use microservices architecture.",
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


@pytest.fixture
def mock_epic_output():
    """Mock epic generation output."""
    return {
        "epics": [
            {
                "id": "EPIC-001",
                "title": "User Authentication",
                "goal": "Enable users to sign up and log in",
                "priority": "P0",
                "priority_reasoning": "Foundation for all other features",
                "dependencies": [],
                "in_scope": ["Email/password auth", "JWT tokens"],
                "out_of_scope": ["SSO", "OAuth"],
                "risks": ["Security vulnerabilities"],
                "assumptions": ["Users have email"],
                "open_questions": ["Password requirements?"],
                "success_metrics": ["100% user signup success"],
                "acceptance_signals": ["Users can log in"],
            }
        ],
        "mermaid_diagram": "```mermaid\nflowchart TD\n    EPIC_001[User Authentication]\n```",
        "summary": "Generated 1 epic for authentication",
    }


@pytest.mark.asyncio
async def test_epic_gen_node_with_valid_state(sample_state_with_research, mock_epic_output):
    """Test epic_gen_node with valid state and mocked LLM."""
    with patch("app.agents.epic.node.genai") as mock_genai:
        # Mock Gemini model
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = json.dumps(mock_epic_output)
        mock_model.generate_content = MagicMock(return_value=mock_response)
        mock_genai.GenerativeModel = MagicMock(return_value=mock_model)
        mock_genai.configure = MagicMock()
        mock_genai.types.GenerationConfig = MagicMock()
        
        # Execute
        result = await epic_gen_node(sample_state_with_research)
        
        # Assertions
        assert "epics" in result
        assert len(result["epics"]) > 0
        assert result["epics"][0]["id"] == "EPIC-001"


@pytest.mark.asyncio
async def test_epic_gen_node_without_user_request():
    """Test epic_gen_node when user_request is missing."""
    state: AgentState = {
        "project_id": "test-project-123",
        "user_request": "",
        "research_notes": "Some research",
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

    result = await epic_gen_node(state)

    assert "epics" in result
    assert len(result["epics"]) > 0
    assert "ERROR" in result["epics"][0]["id"]


@pytest.mark.asyncio
async def test_epic_gen_node_handles_llm_errors(sample_state_with_research):
    """Test epic_gen_node handles LLM errors gracefully."""
    with patch("app.agents.epic.node.genai") as mock_genai:
        mock_genai.configure = MagicMock()
        mock_genai.GenerativeModel = MagicMock(side_effect=Exception("API Error"))
        
        result = await epic_gen_node(sample_state_with_research)
        
        assert "epics" in result
        assert len(result["epics"]) > 0
        assert "ERROR" in result["epics"][0]["id"]

