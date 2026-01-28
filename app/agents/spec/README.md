# Spec Generation Agent

The Spec Generation Agent creates comprehensive, implementation-ready technical specifications for user stories.

## Overview

**Step 5: Spec Generation** - After story selection, this agent:
- Generates detailed technical specifications
- Maps functional requirements to acceptance criteria
- Defines API contracts (if applicable)
- Specifies data model changes (if applicable)
- Identifies security considerations
- Defines error handling strategies
- Creates observability plans
- Maps test cases to acceptance criteria
- Plans implementation with file/module structure
- Generates Mermaid diagrams (sequence, ER)

## Components

- **`node.py`**: Main entry point (`spec_gen_node`)
- **`schema.py`**: Pydantic models for Spec structure
- **`prompts.py`**: System and user prompts for spec generation
- **`mermaid.py`**: Mermaid diagram generation utilities
- **`state.py`**: State update functions for specs

## Spec Structure

Each spec includes:

### Core Sections
- **Overview**: High-level summary of what the spec covers
- **Goals**: Primary objectives this spec achieves
- **Functional Requirements**: Detailed requirements mapped to acceptance criteria
- **API Contracts**: OpenAPI-style endpoint definitions (if applicable)
- **Data Model Changes**: Database schema changes, tables, fields, relationships (if applicable)

### Quality & Operations
- **Security Considerations**: Authentication, authorization, input validation, rate limiting, encryption
- **Error Handling Strategy**: How to handle different error types with HTTP status codes
- **Observability Plan**: Logs, metrics, traces needed for monitoring
- **Test Plan**: Test cases mapped to acceptance criteria (unit, integration, e2e)
- **Implementation Plan**: Files/modules to create or modify

### Diagrams
- **Sequence Diagram**: Mermaid sequence diagram for primary user flow
- **ER Diagram**: Mermaid ER diagram if database changes are involved

## Approval Workflow

The spec generation agent implements an approval gate:

1. **Generate Spec**: Agent generates spec and sets `approval_status` to `"PENDING"`
2. **Review**: Developer reviews the spec
3. **Approve/Reject**: 
   - If approved: Set `approval_status` to `"APPROVED"` → Code generation can proceed
   - If rejected: Provide feedback in `human_feedback` → Regenerate spec

## Usage

### Standalone Usage

```python
import asyncio
from app.agents.spec.node import spec_gen_node
from app.core.state import AgentState

# Initialize state with a selected story
state: AgentState = {
    "project_id": "project-123",
    "user_request": "I want a Kanban board application",
    "research_notes": "Tech Stack: React + FastAPI",
    "selected_epic_id": "EPIC-01",
    "epics": [...],
    "selected_story_id": "US-101",
    "stories": [
        {
            "id": "US-101",
            "title": "Create Task",
            "statement": "As a Developer...",
            "acceptance_criteria": [...],
            "edge_cases": [...],
            ...
        }
    ],
    "spec": None,
    "approval_status": "PENDING",
    ...
}

# Generate spec
result = await spec_gen_node(state)
spec = result["spec"]
approval_status = result["approval_status"]  # "PENDING"
```

### With Feedback/Regeneration

```python
# After reviewing spec, provide feedback
state["human_feedback"] = "Need to add rate limiting section"
state["approval_status"] = "REJECTED"

# Regenerate with feedback
result = await spec_gen_node(state)
```

### Approving Spec

```python
# After reviewing and approving
state["approval_status"] = "APPROVED"
# Now code generation can proceed
```

## Test Script

Run the standalone test:

```bash
cd ayush
python test_spec_standalone.py
```

This will:
1. Create a mock state with a sample story
2. Generate a comprehensive spec
3. Display all sections including diagrams
4. Show approval status

## Integration with LangGraph

The spec agent is designed to work within the LangGraph workflow:

```
Research → Epics → Stories → Spec → Code
                              ↑
                         Approval Gate
```

The `approval_status` field controls whether code generation can proceed:
- `"PENDING"`: Spec generated, awaiting review
- `"APPROVED"`: Spec approved, code generation allowed
- `"REJECTED"`: Spec rejected, regeneration needed

## Mermaid Diagrams

The agent generates two types of Mermaid diagrams:

1. **Sequence Diagram**: Shows the primary user flow with actors and interactions
2. **ER Diagram**: Shows database schema changes (if applicable)

Diagrams are included in the spec output and can be rendered in markdown viewers that support Mermaid.

## Example Output

The spec includes comprehensive sections:

```
📖 OVERVIEW
[High-level summary]

🎯 GOALS
• Goal 1
• Goal 2

📋 FUNCTIONAL REQUIREMENTS
[Requirements mapped to acceptance criteria]

🔌 API CONTRACTS
[Endpoint definitions]

🗄️ DATA MODEL CHANGES
[Schema changes]

🔒 SECURITY CONSIDERATIONS
[Security requirements]

⚠️ ERROR HANDLING STRATEGY
[Error handling approaches]

📊 OBSERVABILITY PLAN
[Logs, metrics, traces]

🧪 TEST PLAN
[Test cases mapped to ACs]

🛠️ IMPLEMENTATION PLAN
[Files to create/modify]

📈 SEQUENCE DIAGRAM
[Mermaid sequence diagram]

🗄️ ER DIAGRAM
[Mermaid ER diagram]
```
