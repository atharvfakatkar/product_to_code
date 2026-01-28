# Research Agent

The Research Agent conducts comprehensive market, technical, and security research before product planning.

## Overview

**Step 2: Research Agent** - Before planning, this agent uses web search tools to find:
- Market competitors and alternatives
- Technical best practices and architectural patterns
- Security guidelines and compliance requirements

It saves these findings as **Research Notes** in the AgentState.

## Components

- **`node.py`**: Main LangGraph node entry point (`research_node`)
- **`prompts.py`**: System and user prompts for the research agent
- **`state.py`**: State update functions for research notes

## Usage

### Standalone Usage

```python
import asyncio
from app.agents.research.node import research_node
from app.core.state import AgentState

# Initialize state
state: AgentState = {
    "project_id": "project-123",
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

# Run research node
result = asyncio.run(research_node(state))
print(result["research_notes"])
```

### Integration with LangGraph

```python
from langgraph.graph import StateGraph
from app.core.state import AgentState
from app.agents.research.node import research_node

# Create graph
workflow = StateGraph(AgentState)

# Add research node
workflow.add_node("research", research_node)

# Set entry point
workflow.set_entry_point("research")

# Compile
app = workflow.compile()
```

## Configuration

Set the following environment variables in `.env`:

```env
# Note: DuckDuckGo search is free and doesn't require an API key!
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-pro  # Optional, defaults to gemini-pro
GEMINI_TEMPERATURE=0.7  # Optional, defaults to 0.7
```

## Output Format

The research notes are structured in markdown format:

```markdown
# Research Notes

## Market Analysis
- Competitors and alternatives
- Market trends

## Technical Best Practices
- Architecture patterns
- Technology choices
- Implementation approaches

## Security Considerations
- Vulnerabilities
- Compliance requirements
- Best practices
```

## Dependencies

- `langchain-google-genai`: For Gemini LLM synthesis
- `duckduckgo-search`: For free, unlimited web search (no API key required)

