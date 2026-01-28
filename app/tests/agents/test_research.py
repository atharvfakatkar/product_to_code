"""Unit tests for the Research Agent."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.agents.research.node import research_node
from app.core.state import AgentState


@pytest.fixture
def sample_state() -> AgentState:
    """Create a sample AgentState for testing."""
    return {
        "project_id": "test-project-123",
        "user_request": "I want a ride-sharing app for dog walkers",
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


@pytest.fixture
def mock_search_results():
    """Mock search results."""
    return [
        {
            "title": "Test Competitor",
            "url": "https://example.com",
            "content": "This is a test competitor description",
            "source": "duckduckgo",
        }
    ]


@pytest.mark.asyncio
async def test_research_node_with_valid_state(sample_state, mock_search_results):
    """Test research_node with valid state and mocked search/LLM."""
    with patch("app.agents.research.node.search_tool") as mock_search_tool:
        # Mock search methods
        mock_search_tool.search_market_competitors = AsyncMock(
            return_value=mock_search_results
        )
        mock_search_tool.search_technical_best_practices = AsyncMock(
            return_value=mock_search_results
        )
        mock_search_tool.search_security_guidelines = AsyncMock(
            return_value=mock_search_results
        )

        # Mock LLM response
        mock_llm_response = MagicMock()
        mock_llm_response.content = "# Research Notes\n\n## Market Analysis\nFound competitors..."
        
        with patch("app.agents.research.node.ChatGoogleGenerativeAI") as mock_llm_class:
            mock_llm_instance = AsyncMock()
            mock_llm_instance.ainvoke = AsyncMock(return_value=mock_llm_response)
            mock_llm_class.return_value = mock_llm_instance

            # Execute
            result = await research_node(sample_state)

            # Assertions
            assert "research_notes" in result
            assert result["research_notes"] is not None
            assert len(result["research_notes"]) > 0

            # Verify search was called
            mock_search_tool.search_market_competitors.assert_called_once()
            mock_search_tool.search_technical_best_practices.assert_called_once()
            mock_search_tool.search_security_guidelines.assert_called_once()


@pytest.mark.asyncio
async def test_research_node_without_user_request():
    """Test research_node when user_request is missing."""
    state: AgentState = {
        "project_id": "test-project-123",
        "user_request": "",  # Empty request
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

    result = await research_node(state)

    assert "research_notes" in result
    assert "Error" in result["research_notes"] or "No user_request" in result["research_notes"]


@pytest.mark.asyncio
async def test_research_node_handles_search_errors(sample_state):
    """Test research_node handles search errors gracefully."""
    with patch("app.agents.research.node.search_tool") as mock_search_tool:
        # Mock search to raise an error
        mock_search_tool.search_market_competitors = AsyncMock(
            side_effect=Exception("Search API error")
        )
        mock_search_tool.search_technical_best_practices = AsyncMock(
            return_value=[]
        )
        mock_search_tool.search_security_guidelines = AsyncMock(return_value=[])

        # Mock LLM
        mock_llm_response = MagicMock()
        mock_llm_response.content = "# Research Notes\n\nLimited results due to search errors."
        
        with patch("app.agents.research.node.ChatGoogleGenerativeAI") as mock_llm_class:
            mock_llm_instance = AsyncMock()
            mock_llm_instance.ainvoke = AsyncMock(return_value=mock_llm_response)
            mock_llm_class.return_value = mock_llm_instance

            # Should not raise exception
            result = await research_node(sample_state)
            assert "research_notes" in result

