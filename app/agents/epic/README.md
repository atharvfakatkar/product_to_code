# Epic Generation Agent

The Epic Generation Agent (Product Manager Agent) converts product requests into prioritized epic backlogs.

## Overview

**Step 3: Epic Generation** - After research, this agent:
- Converts product requests into structured epics
- Prioritizes epics (P0/P1/P2) with reasoning
- Identifies dependencies between epics
- Defines scope boundaries (in-scope/out-of-scope)
- Identifies risks, assumptions, and open questions
- Defines success metrics and acceptance signals
- Generates Mermaid dependency diagrams

## Components

- **`node.py`**: Main LangGraph node entry point (`epic_gen_node`)
- **`schema.py`**: Pydantic models for Epic structure
- **`prompts.py`**: System and user prompts for PM agent
- **`mermaid.py`**: Mermaid diagram generation utilities
- **`state.py`**: State update functions for epics

## Epic Structure

Each epic includes:
- **id**: Unique identifier (e.g., "EPIC-001")
- **title**: Short, descriptive title
- **goal**: High-level objective
- **priority**: P0 (critical), P1 (high), P2 (medium)
- **priority_reasoning**: Explanation for priority
- **dependencies**: List of epic IDs this depends on
- **in_scope**: Features/capabilities included
- **out_of_scope**: Features explicitly excluded
- **risks**: Potential challenges
- **assumptions**: What we assume to be true
- **open_questions**: What needs clarification
- **success_metrics**: How we measure success
- **acceptance_signals**: When is this epic "done"?

## Usage

### Standalone Usage

```python
import asyncio
from app.agents.epic.node import epic_gen_node
from app.core.state import AgentState

# Initialize state with research notes
state: AgentState = {
    "project_id": "project-123",
    "user_request": "I want a ride-sharing app for dog walkers",
    "research_notes": "Market analysis: Competitors include Rover, Wag...",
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

# Run epic generation node
result = await epic_gen_node(state)
print(f"Generated {len(result['epics'])} epics")
for epic in result['epics']:
    print(f"- {epic['id']}: {epic['title']} ({epic['priority']})")
```

### With Constraints/Feedback

```python
# Add constraints for regeneration
state["human_feedback"] = "Must support SSO authentication"
result = await epic_gen_node(state)
```

### Integration with LangGraph

```python
from langgraph.graph import StateGraph
from app.core.state import AgentState
from app.agents.epic.node import epic_gen_node

# Create graph
workflow = StateGraph(AgentState)

# Add epic generation node
workflow.add_node("epic_generation", epic_gen_node)

# Set entry point
workflow.set_entry_point("epic_generation")

# Compile
app = workflow.compile()
```

## Mermaid Diagram

The agent generates a Mermaid flowchart showing epic dependencies:

```mermaid
flowchart TD
    EPIC_001[User Authentication<br/><small>P0</small>]
    EPIC_002[Payment Processing<br/><small>P1</small>]
    EPIC_001 --> EPIC_002
```

## Configuration

Set the following environment variables in `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash  # Optional, defaults to gemini-2.5-flash
GEMINI_TEMPERATURE=0.7  # Optional, defaults to 0.7
```

## Output Format

The epics are stored in state as a list of dictionaries:

```python
{
    "epics": [
        {
            "id": "EPIC-001",
            "title": "User Authentication & Authorization",
            "goal": "Enable secure user signup and login",
            "priority": "P0",
            "priority_reasoning": "Foundation for all user features",
            "dependencies": [],
            "in_scope": ["Email/password auth", "JWT tokens", "Password reset"],
            "out_of_scope": ["SSO", "OAuth", "Biometric auth"],
            "risks": ["Security vulnerabilities", "User data breaches"],
            "assumptions": ["Users have email addresses"],
            "open_questions": ["Password complexity requirements?"],
            "success_metrics": ["100% signup success rate", "Zero security incidents"],
            "acceptance_signals": ["Users can sign up", "Users can log in", "Password reset works"],
            "_mermaid_diagram": "```mermaid\n..."
        }
    ]
}
```

## Dependencies

- `google-generativeai`: For Gemini LLM (epic generation)
- `pydantic`: For structured output validation

## Next Steps

After epic generation:
1. Epics are stored in `state["epics"]`
2. Mermaid diagram is included in epic metadata
3. Ready for human review and approval
4. Once approved, proceed to Story Generation

