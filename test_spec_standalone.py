"""Standalone test script for Spec Generation Agent."""
import asyncio
import os

# Try to load environment variables (mimics the server startup)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  Warning: python-dotenv not installed. Using system environment variables.")

# Import the node logic
from app.agents.spec.node import spec_gen_node
from app.core.state import AgentState

async def test_spec_generation():
    print("🚀 Starting Spec Generation Agent Test (Gemini Powered)...")
    
    # Check if env var exists just for the test runner's sanity
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ Error: .env file not loaded or GEMINI_API_KEY missing.")
        return

    # 1. Mock the State with a story
    mock_state: AgentState = {
        "project_id": "test-spec-123",
        "user_request": "I want a Kanban board application for remote teams.",
        "research_notes": "Competitors: Trello, Jira. Tech Stack: React + FastAPI. Database: PostgreSQL.",
        "selected_epic_id": "EPIC-01",
        "epics": [
            {
                "id": "EPIC-01",
                "title": "Task Management Core",
                "goal": "Allow users to create, move, and delete tasks on a board.",
                "priority": "P0"
            }
        ],
        "selected_story_id": "US-101",
        "stories": [
            {
                "id": "US-101",
                "epic_id": "EPIC-01",
                "title": "Create Task",
                "statement": "As a Frontend Developer, I want to create a new task, so that I can track work items.",
                "acceptance_criteria": [
                    {
                        "scenario": "User creates a task with valid data",
                        "given": "User is on the board page",
                        "when": "User clicks 'Add Task' and fills in title and description",
                        "then": "Task is created and appears on the board"
                    },
                    {
                        "scenario": "User tries to create task without title",
                        "given": "User is on the board page",
                        "when": "User clicks 'Add Task' without entering a title",
                        "then": "Validation error is shown and task is not created"
                    }
                ],
                "edge_cases": [
                    "Network timeout during task creation",
                    "Concurrent task creation by multiple users",
                    "Invalid characters in task title"
                ],
                "non_functional_requirements": [
                    "API response time under 200ms",
                    "Support for 1000+ concurrent users"
                ],
                "estimate": "M",
                "estimate_rationale": "Medium complexity due to validation and error handling",
                "dependencies": []
            }
        ],
        "spec": None,
        "selected_story_id": "US-101",
        "code_files": {},
        "validation_report": None,
        "human_feedback": None,
        "approval_status": "PENDING"
    }

    # 2. Run the Node
    print(f"📋 Generating spec for Story: {mock_state['stories'][0]['title']}...")
    print(f"   Story ID: {mock_state['stories'][0]['id']}")
    print(f"   Statement: {mock_state['stories'][0]['statement']}\n")
    
    try:
        # The node will pick up the key internally from os.environ
        result = await spec_gen_node(mock_state)
        
        # 3. Print Results
        spec = result.get("spec")
        approval_status = result.get("approval_status", "UNKNOWN")
        
        if not spec:
            print("❌ No spec generated.")
            return
        
        print("=" * 80)
        print("GENERATED SPECIFICATION")
        print("=" * 80)
        print(f"Approval Status: {approval_status}\n")
        
        # Overview
        print("📖 OVERVIEW")
        print("-" * 80)
        print(spec.get("overview", "N/A"))
        print()
        
        # Goals
        goals = spec.get("goals", [])
        if goals:
            print("🎯 GOALS")
            print("-" * 80)
            for goal in goals:
                print(f"  • {goal}")
            print()
        
        # Functional Requirements
        func_reqs = spec.get("functional_requirements", [])
        if func_reqs:
            print(f"📋 FUNCTIONAL REQUIREMENTS ({len(func_reqs)})")
            print("-" * 80)
            for req in func_reqs:
                print(f"  [{req.get('requirement_id', 'N/A')}] {req.get('title', 'N/A')}")
                print(f"    Priority: {req.get('priority', 'N/A')}")
                print(f"    Description: {req.get('description', 'N/A')}")
                ac_ids = req.get('acceptance_criteria_ids', [])
                if ac_ids:
                    print(f"    Maps to ACs: {', '.join(ac_ids)}")
                print()
        
        # API Contracts
        api_contracts = spec.get("api_contracts", [])
        if api_contracts:
            print(f"🔌 API CONTRACTS ({len(api_contracts)})")
            print("-" * 80)
            for contract in api_contracts:
                print(f"  {contract.get('method', 'N/A')} {contract.get('path', 'N/A')}")
                print(f"    Description: {contract.get('description', 'N/A')}")
                status_codes = contract.get('status_codes', [])
                if status_codes:
                    print(f"    Status Codes: {', '.join(map(str, status_codes))}")
                print()
        
        # Data Model Changes
        data_changes = spec.get("data_model_changes", [])
        if data_changes:
            print(f"🗄️  DATA MODEL CHANGES ({len(data_changes)})")
            print("-" * 80)
            for change in data_changes:
                print(f"  {change.get('operation', 'N/A')}: {change.get('table_name', 'N/A')}")
                print(f"    Description: {change.get('description', 'N/A')}")
                fields = change.get('fields', [])
                if fields:
                    print(f"    Fields ({len(fields)}):")
                    for field in fields:
                        print(f"      - {field.get('name', 'N/A')}: {field.get('type', 'N/A')}")
                print()
        
        # Security Considerations
        security = spec.get("security_considerations", [])
        if security:
            print(f"🔒 SECURITY CONSIDERATIONS ({len(security)})")
            print("-" * 80)
            for sec in security:
                print(f"  [{sec.get('category', 'N/A')}] {sec.get('description', 'N/A')}")
                impl_notes = sec.get('implementation_notes')
                if impl_notes:
                    print(f"    Implementation: {impl_notes}")
                print()
        
        # Error Handling
        error_handling = spec.get("error_handling_strategy", [])
        if error_handling:
            print(f"⚠️  ERROR HANDLING STRATEGY ({len(error_handling)})")
            print("-" * 80)
            for err in error_handling:
                print(f"  {err.get('error_type', 'N/A')}: {err.get('handling_approach', 'N/A')}")
                status = err.get('http_status_code')
                if status:
                    print(f"    HTTP Status: {status}")
                print()
        
        # Observability
        observability = spec.get("observability_plan", [])
        if observability:
            print(f"📊 OBSERVABILITY PLAN ({len(observability)})")
            print("-" * 80)
            for obs in observability:
                print(f"  [{obs.get('type', 'N/A')}] {obs.get('name', 'N/A')}")
                print(f"    {obs.get('description', 'N/A')}")
                print()
        
        # Test Plan
        test_plan = spec.get("test_plan", [])
        if test_plan:
            print(f"🧪 TEST PLAN ({len(test_plan)})")
            print("-" * 80)
            for test in test_plan:
                print(f"  [{test.get('test_type', 'N/A')}] {test.get('test_name', 'N/A')}")
                print(f"    Description: {test.get('description', 'N/A')}")
                ac_id = test.get('acceptance_criterion_id')
                if ac_id:
                    print(f"    Maps to AC: {ac_id}")
                print()
        
        # Implementation Plan
        impl_plan = spec.get("implementation_plan", [])
        if impl_plan:
            print(f"🛠️  IMPLEMENTATION PLAN ({len(impl_plan)})")
            print("-" * 80)
            for file in impl_plan:
                print(f"  [{file.get('operation', 'N/A')}] {file.get('path', 'N/A')}")
                print(f"    {file.get('description', 'N/A')}")
                deps = file.get('dependencies', [])
                if deps:
                    print(f"    Dependencies: {', '.join(deps)}")
                print()
        
        # Mermaid Diagrams
        sequence_diagram = spec.get("sequence_diagram")
        if sequence_diagram:
            print("📈 SEQUENCE DIAGRAM")
            print("-" * 80)
            print(sequence_diagram)
            print()
        
        er_diagram = spec.get("er_diagram")
        if er_diagram:
            print("🗄️  ER DIAGRAM")
            print("-" * 80)
            print(er_diagram)
            print()
        
        # Summary
        summary = spec.get("summary", "")
        if summary:
            print("📝 SUMMARY")
            print("-" * 80)
            print(summary)
            print()
        
        print("=" * 80)
        print(f"✅ Spec generated successfully! Approval Status: {approval_status}")
        print("=" * 80)

    except Exception as e:
        print(f"❌ Error during generation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_spec_generation())
