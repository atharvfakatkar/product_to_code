"""Standalone test script for Code Generation and Validation Agents."""
import asyncio
import os

# Try to load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  Warning: python-dotenv not installed. Using system environment variables.")

# Import the node logic
from app.agents.code.node import code_gen_node
from app.agents.validation.node import validation_node
from app.core.state import AgentState


async def test_code_generation_and_validation():
    print("🚀 Starting Code Generation and Validation Test...")
    
    # Check if env var exists
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ Error: .env file not loaded or GEMINI_API_KEY missing.")
        return

    # 1. Mock the State with an approved spec
    mock_state: AgentState = {
        "project_id": "test-code-123",
        "user_request": "I want a simple REST API for managing tasks.",
        "research_notes": "Tech Stack: FastAPI, SQLAlchemy, PostgreSQL. Use async/await patterns.",
        "selected_epic_id": "EPIC-01",
        "epics": [
            {
                "id": "EPIC-01",
                "title": "Task Management API",
                "goal": "Create a REST API for task management",
                "priority": "P0"
            }
        ],
        "selected_story_id": "US-101",
        "stories": [
            {
                "id": "US-101",
                "epic_id": "EPIC-01",
                "title": "Create Task Endpoint",
                "statement": "As a Backend Developer, I want to create a POST endpoint to create tasks, so that users can add new tasks.",
                "acceptance_criteria": [
                    {
                        "scenario": "Create task with valid data",
                        "given": "API is running",
                        "when": "POST request sent to /tasks with valid JSON",
                        "then": "Task is created and 201 status returned"
                    },
                    {
                        "scenario": "Create task with invalid data",
                        "given": "API is running",
                        "when": "POST request sent with missing required fields",
                        "then": "400 error returned with validation message"
                    }
                ],
                "edge_cases": [
                    "Empty title",
                    "Very long title (>255 chars)",
                    "Invalid JSON"
                ],
                "non_functional_requirements": [
                    "Response time under 200ms",
                    "Support for 1000+ concurrent requests"
                ],
                "estimate": "M",
                "estimate_rationale": "Medium complexity",
                "dependencies": []
            }
        ],
        "spec": {
            "overview": "Create a REST API endpoint for creating tasks with validation and error handling.",
            "goals": [
                "Implement POST /tasks endpoint",
                "Add input validation",
                "Handle errors gracefully"
            ],
            "functional_requirements": [
                {
                    "requirement_id": "REQ-1",
                    "title": "Create Task Endpoint",
                    "description": "POST endpoint that accepts task data and creates a new task",
                    "acceptance_criteria_ids": ["AC-1"],
                    "priority": "MUST"
                }
            ],
            "api_contracts": [
                {
                    "method": "POST",
                    "path": "/tasks",
                    "description": "Create a new task",
                    "request_body": {
                        "title": "string (required)",
                        "description": "string (optional)",
                        "status": "string (optional, default: 'pending')"
                    },
                    "response_body": {
                        "id": "integer",
                        "title": "string",
                        "description": "string",
                        "status": "string",
                        "created_at": "datetime"
                    },
                    "status_codes": [201, 400, 422]
                }
            ],
            "data_model_changes": [
                {
                    "table_name": "tasks",
                    "operation": "CREATE",
                    "fields": [
                        {"name": "id", "type": "integer", "constraints": ["PK", "NOT_NULL"]},
                        {"name": "title", "type": "string(255)", "constraints": ["NOT_NULL"]},
                        {"name": "description", "type": "text", "constraints": []},
                        {"name": "status", "type": "string(50)", "constraints": ["NOT_NULL"]},
                        {"name": "created_at", "type": "datetime", "constraints": ["NOT_NULL"]}
                    ],
                    "description": "Create tasks table"
                }
            ],
            "security_considerations": [
                {
                    "category": "input_validation",
                    "description": "Validate all input fields, sanitize strings",
                    "implementation_notes": "Use Pydantic models for validation"
                }
            ],
            "error_handling_strategy": [
                {
                    "error_type": "validation",
                    "handling_approach": "Return 422 with detailed error messages",
                    "http_status_code": 422
                },
                {
                    "error_type": "server_error",
                    "handling_approach": "Return 500 with generic error message",
                    "http_status_code": 500
                }
            ],
            "observability_plan": [
                {
                    "type": "log",
                    "name": "task_creation",
                    "description": "Log when tasks are created",
                    "level": "INFO"
                }
            ],
            "test_plan": [
                {
                    "test_name": "test_create_task_success",
                    "acceptance_criterion_id": "AC-1",
                    "test_type": "integration",
                    "description": "Test successful task creation",
                    "steps": ["Send POST request", "Verify 201 response", "Verify task in DB"],
                    "expected_result": "Task created successfully"
                }
            ],
            "implementation_plan": [
                {
                    "path": "src/api/routes.py",
                    "operation": "CREATE",
                    "description": "Create FastAPI routes for task endpoints"
                },
                {
                    "path": "src/models/task.py",
                    "operation": "CREATE",
                    "description": "Create Task model"
                },
                {
                    "path": "tests/test_routes.py",
                    "operation": "CREATE",
                    "description": "Create tests for task routes"
                }
            ],
            "summary": "Simple REST API for task management"
        },
        "code_files": {},
        "validation_report": None,
        "human_feedback": None,
        "approval_status": "APPROVED"  # Spec is approved
    }

    # 2. Generate Code
    print("\n" + "=" * 80)
    print("STEP 1: CODE GENERATION")
    print("=" * 80)
    print(f"📋 Generating code for Story: {mock_state['stories'][0]['title']}...")
    
    try:
        code_result = await code_gen_node(mock_state)
        code_files = code_result.get("code_files", {})
        
        if not code_files:
            print("❌ No code files generated.")
            return
        
        print(f"\n✅ Generated {len(code_files)} code files:\n")
        for file_path in code_files.keys():
            print(f"  📄 {file_path}")
        
        # Update state with generated code
        mock_state["code_files"] = code_files
        
    except Exception as e:
        print(f"❌ Error during code generation: {e}")
        import traceback
        traceback.print_exc()
        return

    # 3. Run Validation
    print("\n" + "=" * 80)
    print("STEP 2: VALIDATION")
    print("=" * 80)
    print("🔍 Running validation pipeline...\n")
    
    try:
        validation_result = await validation_node(mock_state, max_auto_fix_attempts=2)
        validation_report = validation_result.get("validation_report", {})
        
        # Display validation results
        print("\n" + "-" * 80)
        print("VALIDATION RESULTS")
        print("-" * 80)
        
        overall_success = validation_report.get("success", False)
        print(f"Overall Status: {'✅ PASSED' if overall_success else '❌ FAILED'}\n")
        
        # Pytest results
        pytest_results = validation_report.get("pytest", {})
        print("📊 Pytest Results:")
        print(f"  Status: {'✅ PASSED' if pytest_results.get('success') else '❌ FAILED'}")
        print(f"  Tests Total: {pytest_results.get('tests_total', 0)}")
        print(f"  Tests Passed: {pytest_results.get('tests_passed', 0)}")
        print(f"  Tests Failed: {pytest_results.get('tests_failed', 0)}")
        
        failures = pytest_results.get("failures", [])
        if failures:
            print(f"\n  Failures ({len(failures)}):")
            for failure in failures[:5]:  # Show first 5 failures
                print(f"    - {failure.get('nodeid', 'Unknown test')}")
                if failure.get('message'):
                    msg_lines = failure['message'].split('\n')[:3]
                    for line in msg_lines:
                        print(f"      {line}")
        
        # Ruff check results
        ruff_results = validation_report.get("ruff_check", {})
        print(f"\n🔍 Ruff Linting:")
        print(f"  Status: {'✅ PASSED' if ruff_results.get('success') else '❌ FAILED'}")
        if ruff_results.get("skipped"):
            print(f"  {ruff_results.get('message', 'Skipped')}")
        else:
            issues = ruff_results.get("issues", [])
            if issues:
                print(f"  Issues Found: {len(issues)}")
                for issue in issues[:5]:  # Show first 5 issues
                    print(f"    - {issue}")
        
        # Ruff format results
        format_results = validation_report.get("ruff_format", {})
        print(f"\n📝 Ruff Format Check:")
        print(f"  Status: {'✅ PASSED' if format_results.get('success') else '❌ FAILED'}")
        if format_results.get("needs_formatting"):
            print("  ⚠️  Code needs formatting (run 'ruff format')")
        
        print("\n" + "=" * 80)
        
        if overall_success:
            print("✅ VALIDATION PASSED - Code is ready!")
        else:
            print("❌ VALIDATION FAILED - Review errors above")
            print("💡 Tip: Auto-fix was attempted. Check if fixes were applied.")
        
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ Error during validation: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_code_generation_and_validation())
