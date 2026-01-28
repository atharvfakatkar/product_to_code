"""Standalone test script for Research Agent."""
import asyncio
from app.agents.research.node import research_node
from app.core.state import AgentState

async def main():
    # Initialize AgentState with a product request
    state: AgentState = {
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

    print("🔍 Starting Research Agent...")
    print(f"📝 Product Request: {state['user_request']}\n")

    # Run the research node
    result = await research_node(state)

    # Display results
    print("=" * 80)
    print("RESEARCH NOTES:")
    print("=" * 80)
    print(result.get("research_notes", "No research notes generated"))
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())

