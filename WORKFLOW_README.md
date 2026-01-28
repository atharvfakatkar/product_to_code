# Complete Product-to-Code Workflow

This document describes the complete workflow system that connects all agents and provides API endpoints for execution and export.

## Overview

The system provides a complete pipeline from product request to generated code:

```
Product Request → Research → Epics → Stories → Spec → Code → Validation → Export
```

## Architecture

### LangGraph Workflow

The workflow is defined in `app/core/graph.py` and connects all agents:

1. **Research Agent** - Conducts market/technical research
2. **Epic Generation Agent** - Generates prioritized epics
3. **Story Generation Agent** - Breaks down epics into user stories
4. **Spec Generation Agent** - Creates technical specifications
5. **Code Generation Agent** - Generates Python/FastAPI code
6. **Validation Agent** - Runs tests and linting
7. **Export Agent** - Packages everything into zip files

### FastAPI Endpoints

The API is defined in `app/api/workflow.py`:

- `POST /workflow/start` - Start complete workflow
- `POST /workflow/export/zip` - Export project as zip file
- `POST /workflow/export/markdown` - Export documentation as Markdown

## Usage

### 1. Start the FastAPI Server

```bash
cd ayush
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Start a Workflow

```bash
curl -X POST "http://localhost:8000/workflow/start" \
  -H "Content-Type: application/json" \
  -d '{
    "product_request": "I want a REST API for managing tasks",
    "project_id": "my-project-123"
  }'
```

Response:
```json
{
  "project_id": "my-project-123",
  "status": "completed",
  "message": "Workflow completed successfully",
  "state": {
    "project_id": "my-project-123",
    "user_request": "...",
    "research_notes": "...",
    "epics": [...],
    "stories": [...],
    "spec": {...},
    "code_files": {...},
    "validation_report": {...}
  }
}
```

### 3. Export as ZIP

```bash
curl -X POST "http://localhost:8000/workflow/export/zip" \
  -H "Content-Type: application/json" \
  -d @state.json \
  --output project.zip
```

The zip file contains:
- All generated code files
- `DOCUMENTATION.md` - Complete project documentation
- `README.md` - Project overview
- `exports/epics.json` - Epics in JSON format
- `exports/stories.json` - Stories in JSON format
- `exports/spec.json` - Specification in JSON format
- `exports/validation_report.json` - Validation results
- `exports/complete_state.json` - Complete state snapshot

### 4. Export as Markdown

```bash
curl -X POST "http://localhost:8000/workflow/export/markdown" \
  -H "Content-Type: application/json" \
  -d @state.json
```

Returns Markdown documentation with all project details.

## Python Client Example

```python
import requests
import json

# Start workflow
response = requests.post(
    "http://localhost:8000/workflow/start",
    json={
        "product_request": "I want a REST API for managing tasks",
        "project_id": "my-project-123"
    },
    timeout=600  # 10 minutes
)

result = response.json()
state = result["state"]

# Export as ZIP
zip_response = requests.post(
    "http://localhost:8000/workflow/export/zip",
    json=state,
    stream=True
)

with open("project.zip", "wb") as f:
    for chunk in zip_response.iter_content(chunk_size=8192):
        f.write(chunk)

print("✅ Project exported to project.zip")
```

## Test Script

Run the test script to see the complete workflow:

```bash
python test_workflow_api.py
```

This will:
1. Start a workflow
2. Export Markdown documentation
3. Export ZIP file
4. Save both to disk

## Workflow Flow

### Automated Flow (Current Implementation)

For demo purposes, the workflow auto-approves at each step:

1. Research → Epic Generation
2. Auto-select first epic → Auto-approve → Story Generation
3. Auto-select first story → Spec Generation
4. Auto-approve spec → Code Generation
5. Validation (with auto-fix)
6. Export ready

### Production Flow (With Human Review)

In production, you would:

1. Research → Epic Generation
2. **Pause for human review** → Approve/Reject → Story Generation
3. Story Generation → Spec Generation
4. **Pause for human review** → Approve/Reject → Code Generation
5. Validation → Export

## Export Contents

### ZIP File Structure

```
project_<id>.zip
├── DOCUMENTATION.md          # Complete documentation
├── README.md                 # Project overview
├── exports/
│   ├── epics.json           # Epics in JSON
│   ├── stories.json         # Stories in JSON
│   ├── spec.json            # Specification in JSON
│   ├── validation_report.json # Validation results
│   └── complete_state.json  # Full state snapshot
└── <generated code files>   # All source code files
```

### Documentation Format

The `DOCUMENTATION.md` includes:
- Product request
- Research notes
- Epics with priorities and dependencies
- User stories with acceptance criteria
- Technical specification
- API contracts
- Security considerations
- Test plan
- Validation report
- Code files summary

## Configuration

Set environment variables in `.env`:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
GEMINI_TEMPERATURE=0
```

## Error Handling

The workflow handles errors at each step:
- If research fails, workflow continues with empty research notes
- If epic generation fails, returns error in response
- If validation fails, auto-fix is attempted (up to 2 retries)
- All errors are captured in the validation report

## Next Steps

1. **Add Database Persistence**: Store state in PostgreSQL
2. **Add WebSocket Streaming**: Real-time progress updates
3. **Add Human Review Endpoints**: Pause/resume workflow
4. **Add PDF Export**: Convert Markdown to PDF
5. **Add Authentication**: Secure API endpoints

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
