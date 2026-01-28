# Validation Agent

The Validation Agent runs automated validation on generated code and provides auto-fix capabilities.

## Overview

**Step 7: Validation** - After code generation, this agent:
- Runs pytest to execute unit/integration tests
- Runs ruff for linting (code quality checks)
- Runs ruff format check (code formatting)
- Attempts auto-fixes for validation failures
- Generates comprehensive validation reports

## Components

- **`node.py`**: Main validation node (`validation_node`)
- **`validator.py`**: Validation utilities (pytest, ruff runners)
- **`auto_fix.py`**: Auto-fix logic using LLM
- **`state.py`**: State update functions

## Validation Pipeline

The validation pipeline runs three checks:

1. **Pytest**: Runs all tests and reports pass/fail
2. **Ruff Check**: Lints code for quality issues
3. **Ruff Format**: Checks code formatting

All checks must pass for validation to succeed.

## Auto-Fix Capability

If validation fails, the agent can automatically attempt fixes:

1. **Collect Issues**: Gathers pytest failures and ruff issues
2. **Group by File**: Groups issues by file path
3. **Generate Fixes**: Uses LLM to generate fixed code
4. **Re-validate**: Runs validation again on fixed code
5. **Repeat**: Up to `max_auto_fix_attempts` times (default: 3)

## Usage

### Basic Validation (No Auto-Fix)

```python
from app.agents.validation.node import validation_node_no_auto_fix

result = await validation_node_no_auto_fix(state)
validation_report = result["validation_report"]
```

### Validation with Auto-Fix

```python
from app.agents.validation.node import validation_node

# Run validation with up to 3 auto-fix attempts
result = await validation_node(state, max_auto_fix_attempts=3)
validation_report = result["validation_report"]
```

### Direct Validation (Without State)

```python
from app.agents.validation.validator import validate_code

code_files = {
    "src/api.py": "# code...",
    "tests/test_api.py": "# tests...",
}

report = validate_code(code_files)
success = report["success"]
```

## Validation Report Structure

```python
{
    "success": bool,  # Overall validation status
    "pytest": {
        "success": bool,
        "tests_total": int,
        "tests_passed": int,
        "tests_failed": int,
        "failures": [
            {
                "nodeid": "test_file.py::test_function",
                "message": "Error message",
                "file": "test_file.py"
            }
        ],
        "stdout": str,
        "stderr": str
    },
    "ruff_check": {
        "success": bool,
        "issues": [str],  # List of linting issues
        "stdout": str,
        "stderr": str
    },
    "ruff_format": {
        "success": bool,
        "needs_formatting": bool,
        "stdout": str,
        "stderr": str
    },
    "summary": {
        "pytest_passed": bool,
        "ruff_passed": bool,
        "format_passed": bool
    }
}
```

## Requirements

The validation agent requires:
- **pytest**: For running tests (`pip install pytest pytest-json-report`)
- **ruff**: For linting and formatting (`pip install ruff`)

If tools are not installed, validation will skip those checks (with warnings).

## Temporary Project Creation

The validator creates a temporary directory structure:
- Creates all files from `code_files` dict
- Runs validation tools in the temp directory
- Cleans up temp directory after validation

This ensures:
- No pollution of the main project
- Isolated validation environment
- Safe parallel validation runs

## Auto-Fix Process

1. **Issue Collection**: Gathers all validation failures
2. **LLM Prompt**: Builds prompt with original code + errors
3. **Fix Generation**: LLM generates fixed code
4. **Code Update**: Updates `code_files` in state
5. **Re-validation**: Runs validation again

### Auto-Fix Limitations

- May not fix all issues in one attempt
- May introduce new issues (re-validated)
- Limited by `max_auto_fix_attempts`
- Requires `GEMINI_API_KEY` for LLM fixes

## Error Handling

The validator handles:
- Missing validation tools (skips with warnings)
- Timeout errors (5 min for pytest, 1 min for ruff)
- File system errors
- JSON parsing errors

All errors are captured in the validation report.

## Integration with LangGraph

The validation agent fits into the workflow:

```
Code Generation → Validation → [Auto-Fix] → Validation → End
                                      ↑
                                 If failed
```

The validation report is stored in `validation_report` field of state.

## Test Script

Run the standalone test:

```bash
cd ayush
python test_code_standalone.py
```

This demonstrates:
- Code generation
- Validation pipeline
- Auto-fix attempts
- Validation report display
