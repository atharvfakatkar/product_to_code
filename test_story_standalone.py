"""Standalone test script for Story Generation Agent."""
import asyncio
import os

# Try to load environment variables (mimics the server startup)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  Warning: python-dotenv not installed. Using system environment variables.")

# Import the node logic
from app.agents.story.node import story_gen_node
from app.core.state import AgentState

async def test_story_generation():
    print("🚀 Starting Story Agent Test (Gemini Powered)...")
    
    # Check if env var exists just for the test runner's sanity
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ Error: .env file not loaded or GEMINI_API_KEY missing.")
        return

    # 1. Mock the State
    mock_state: AgentState = {
        "project_id": "test-gemini-123",
        "user_request": "I want a Kanban board application for remote teams.",
        "research_notes": "Competitors: Trello, Jira. Tech Stack: React + FastAPI.",
        "selected_epic_id": "EPIC-01",
        "epics": [
            {
                "id": "EPIC-01",
                "title": "Task Management Core",
                "goal": "Allow users to create, move, and delete tasks on a board.",
                "priority": "P0"
            }
        ],
        "stories": [],
        "selected_story_id": None,
        "spec": None,
        "code_files": {},
        "validation_report": None,
        "human_feedback": None,
        "approval_status": "PENDING"
    }

    # 2. Run the Node
    print(f"📋 Generating stories for Epic: {mock_state['epics'][0]['title']}...")
    
    try:
        # The node will pick up the key internally from os.environ
        result = await story_gen_node(mock_state)
        
        # 3. Print Results
        stories = result["stories"]
        print(f"\n✅ Generated {len(stories)} Stories:\n")
        
        for idx, story in enumerate(stories, 1):
            print(f"📖 Story {idx}: [{story['id']}] {story['title']}")
            print(f"   Estimate: {story['estimate']} - {story.get('estimate_rationale', 'N/A')}")
            print(f"   Statement: {story['statement']}")
            
            if story.get('acceptance_criteria'):
                print(f"   Acceptance Criteria ({len(story['acceptance_criteria'])} scenarios):")
                for ac in story['acceptance_criteria']:
                    print(f"     • {ac.get('scenario', 'N/A')}")
                    print(f"       Given: {ac.get('given', 'N/A')}")
                    print(f"       When: {ac.get('when', 'N/A')}")
                    print(f"       Then: {ac.get('then', 'N/A')}")
            
            if story.get('edge_cases'):
                print(f"   Edge Cases ({len(story['edge_cases'])}):")
                for ec in story['edge_cases']:
                    print(f"     • {ec}")
            
            if story.get('non_functional_requirements'):
                print(f"   Non-Functional Requirements ({len(story['non_functional_requirements'])}):")
                for nfr in story['non_functional_requirements']:
                    print(f"     • {nfr}")
            
            if story.get('dependencies'):
                print(f"   Dependencies: {', '.join(story['dependencies'])}")
            
            print("-" * 80)

    except Exception as e:
        print(f"❌ Error during generation: {e}")

if __name__ == "__main__":
    asyncio.run(test_story_generation())