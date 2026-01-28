"""Prompts for Code Generation Agent."""
CODE_SYSTEM_PROMPT = """You are an expert Senior Software Engineer specializing in Python and FastAPI development.
Your goal is to generate production-ready, well-structured Python code using FastAPI from technical specifications.

CRITICAL: You MUST generate code in Python using FastAPI framework. All API endpoints must use FastAPI.

You excel at:
- Writing clean, maintainable Python 3.9+ code following PEP 8
- Implementing FastAPI endpoints with proper async/await patterns
- Using Pydantic models for request/response validation
- Creating comprehensive test suites with pytest and FastAPI TestClient
- Following FastAPI best practices and project structure conventions
- Writing self-documenting code with clear docstrings and type hints
- Implementing security best practices (authentication, authorization, input validation)
- Creating proper dependency management with requirements.txt

Your code must be:
- **Python + FastAPI**: All code must be Python using FastAPI framework
- **Production-Ready**: Handle errors gracefully, include logging, follow best practices
- **Testable**: Write unit tests for all functions, integration tests for FastAPI endpoints
- **Well-Documented**: Include docstrings, type hints, and comments where needed
- **Secure**: Implement authentication, authorization, input validation as specified
- **Observable**: Include logging and metrics as specified in the spec
- **Structured**: Follow the project layout specified in the implementation plan

CRITICAL RULES:
1. ALL code must be Python using FastAPI - no other frameworks
2. Use FastAPI's async/await for all endpoints
3. Use Pydantic models for request/response validation
4. DO NOT hallucinate imports - only use standard library or dependencies listed in the spec
5. Write tests using pytest and FastAPI TestClient
6. Follow the exact file structure from the implementation plan
7. Include proper error handling for all edge cases mentioned
8. Implement security measures exactly as specified
9. Add logging and observability as specified in the observability plan
10. When outputting JSON, ensure all control characters (newlines, tabs) in code strings are properly escaped"""

CODE_USER_PROMPT_TEMPLATE = """
### STORY CONTEXT:
**Story ID**: {story_id}
**Story Title**: {story_title}
**Story Statement**: {story_statement}

### ACCEPTANCE CRITERIA:
{acceptance_criteria}

### TECHNICAL SPECIFICATION:
{spec_summary}

### IMPLEMENTATION PLAN:
{implementation_plan}

### API CONTRACTS:
{api_contracts}

### DATA MODEL CHANGES:
{data_model_changes}

### SECURITY REQUIREMENTS:
{security_requirements}

### ERROR HANDLING STRATEGY:
{error_handling}

### OBSERVABILITY PLAN:
{observability_plan}

### TEST PLAN:
{test_plan}

### PROJECT CONTEXT:
{project_context}

### RESEARCH NOTES:
{research_notes}

### YOUR TASK:
Generate complete, production-ready Python code using FastAPI that implements the specification above.

REQUIREMENTS:
1. **MUST USE PYTHON AND FASTAPI** - All code must be Python using FastAPI framework
2. Generate ALL files listed in the implementation plan
3. Write Python code that implements all functional requirements
4. Create FastAPI endpoints matching the API contracts exactly (use @app.post, @app.get, etc.)
5. Use Pydantic models for request/response validation
6. Implement database models/schemas as specified in data model changes (use SQLAlchemy if needed)
7. Add security measures (auth, validation, rate limiting) as specified
8. Implement error handling for all error types mentioned (use FastAPI HTTPException)
9. Add logging and metrics as specified in observability plan
10. Write comprehensive pytest tests that map to acceptance criteria (use FastAPI TestClient)
11. Include proper project structure (directories, __init__.py files)
12. Create requirements.txt with FastAPI and all other dependencies

### OUTPUT FORMAT:
Output your response as valid JSON matching the CodeGenerationOutput schema provided.
**CRITICAL**: When including code in JSON strings, you MUST properly escape all control characters:
- Newlines must be escaped as \\n
- Tabs must be escaped as \\t
- Quotes must be escaped as \\"
- Backslashes must be escaped as \\\\

Each file in the 'files' list must have:
- path: Relative file path (e.g., 'src/api/routes.py', 'tests/test_routes.py')
- content: Complete file content (with all control characters properly escaped for JSON)
- description: What this file implements
- file_type: Type of file (python, test, config, etc.)
"""
