# Code Generation Agent

The Code Generation Agent generates production-ready code from approved technical specifications.

## Overview

**Step 6: Code Generation** - After spec approval, this agent:
- Generates complete code files following the implementation plan
- Creates API endpoints matching API contracts
- Implements database models/schemas
- Adds security measures (auth, validation, rate limiting)
- Implements error handling strategies
- Adds observability (logging, metrics)
- Writes comprehensive tests mapped to acceptance criteria
- Creates proper project structure

## Components

- **`node.py`**: Main entry point (`code_gen_node`)
- **`schema.py`**: Pydantic models for code generation output
- **`prompts.py`**: System and user prompts for code generation
- **`state.py`**: State update functions

## Prerequisites

The spec must be **APPROVED** before code generation can proceed:
- `approval_status` must be `"APPROVED"`
- `spec` must exist in state
- `selected_story_id` must point to a valid story

## Code Generation Process

1. **Check Approval**: Verifies spec is approved
2. **Extract Context**: Gets story, spec, and project context
3. **Format Prompts**: Builds comprehensive prompt with all spec details
4. **Generate Code**: Uses Gemini to generate code files
5. **Update State**: Stores generated files in `code_files` dict

## Output Format

The agent generates a dictionary mapping file paths to content:

```python
{
    "code_files": {
        "src/api/routes.py": "# Generated code...",
        "src/models/task.py": "# Generated code...",
        "tests/test_routes.py": "# Generated tests...",
    }
}
```

## Usage

### Standalone Usage

```python
import asyncio
from app.agents.code.node import code_gen_node
from app.core.state import AgentState

# State must have approved spec
state: AgentState = {
    "approval_status": "APPROVED",
    "spec": {...},
    "selected_story_id": "US-101",
    "stories": [...],
    "code_files": {},
    ...
}

# Generate code
result = await code_gen_node(state)
code_files = result["code_files"]
```

### Integration with Validation

```python
# Generate code
code_result = await code_gen_node(state)
state["code_files"] = code_result["code_files"]

# Validate code
from app.agents.validation.node import validation_node
validation_result = await validation_node(state)
```

## Code Quality

The generated code:
- Follows PEP 8 style guidelines
- Includes type hints and docstrings
- Implements proper error handling
- Includes comprehensive tests
- Follows security best practices
- Includes observability (logging/metrics)

## Test Script

Run the standalone test:

```bash
cd ayush
python test_code_standalone.py
```

This will:
1. Generate code from a sample spec
2. Run validation (pytest, ruff)
3. Attempt auto-fixes if validation fails
4. Display validation results

## Integration with LangGraph

The code agent is designed to work within the LangGraph workflow:

```
Research → Epics → Stories → Spec → Code → Validation
                              ↑              ↑
                         Approval Gate   Auto-Fix Loop
```

## File Structure

The agent generates files following the implementation plan from the spec:
- Source files in `src/` directory
- Test files in `tests/` directory
- Configuration files as needed
- Proper `__init__.py` files for Python packages
