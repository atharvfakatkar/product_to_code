Here is the comprehensive backend technical specification for the **AI Product-to-Code System**. This document is structured for direct consumption by a coding agent or senior engineer.

# Backend Technical Specification: HUS 26.1.1 "Product-to-Code"

## 1. System Architecture & Tech Stack

* **Runtime:** Python 3.11+
* **Framework:** FastAPI (Async)
* **Orchestration:** LangGraph (State management, cyclicity, persistence)
* **Database:** PostgreSQL 16+ with `pgvector` extension
* **ORM:** SQLAlchemy (Async) + Alembic (Migrations)
* **LLM Interface:** LangChain / `langchain-openai`
* **Observability:** Langfuse SDK
* **Validation:** Subprocess management for `pytest`, `ruff`

---

## 2. Database Schema (PostgreSQL)

The database must support standard relational data, vector embeddings, and LangGraph checkpoints.

### 2.1 Core Tables

* **Users:** `id (UUID)`, `email`, `password_hash`, `role (ENUM: ADMIN, USER)`, `created_at`
* **Projects:** `id (UUID)`, `user_id (FK)`, `name`, `status`, `created_at`
* **Runs:** `id (UUID)`, `project_id (FK)`, `status (ENUM: RUNNING, PAUSED, COMPLETED, FAILED)`, `current_step`, `checkpointer_thread_id`
* **Artifacts:** Stores the generated output for semantic search.
* `id (UUID)`, `project_id`, `type (ENUM: EPIC, STORY, SPEC, CODE)`, `content (JSONB)`, `vector_embedding (VECTOR[1536])`, `parent_artifact_id` (for traceability)



### 2.2 LangGraph Persistence

Use `langgraph.checkpoint.postgres`. This requires a specific table structure (usually handled by the library, but ensure the connection string is configured) to store the serialized state of the agent graph.

---

## 3. Data Structures & State Management (LangGraph)

The core of the system is the `AgentState`. This dictionary is passed between all nodes in the graph.

```python
from typing import TypedDict, List, Optional, Dict, Any

class AgentState(TypedDict):
    # Context
    project_id: str
    user_request: str
    
    # Artifacts (Progressive)
    research_notes: Optional[str]
    epics: List[Dict[str, Any]]        # List of Epic objects
    selected_epic_id: Optional[str]    # Logic focus
    stories: List[Dict[str, Any]]      # Stories for the selected Epic
    selected_story_id: Optional[str]   # Logic focus
    spec: Optional[Dict[str, Any]]     # Spec for the selected Story
    code_files: Dict[str, str]         # Filename -> Content map
    
    # Validation & Feedback
    validation_report: Optional[Dict[str, Any]]
    human_feedback: Optional[str]      # Injected during pause
    approval_status: str               # "PENDING", "APPROVED", "REJECTED"

```

---

## 4. API Specification (FastAPI)

### 4.1 Authentication & Project Management

* `POST /auth/signup`: Create user.
* `POST /auth/login`: Return JWT.
* `POST /projects`: Create new project bucket.
* `GET /projects`: List user projects.

### 4.2 Workflow Control (The "Remote Control")

These endpoints interact directly with the LangGraph runner.

* `POST /projects/{id}/start`:
* Input: `product_request` (str), `files` (optional).
* Action: Initializes `AgentState` and starts the graph execution thread.


* `GET /projects/{id}/state`:
* Action: Fetches the current snapshot from LangGraph checkpointer. Returns current node and generic state.


* `POST /projects/{id}/human-feedback`:
* Input: `action` (APPROVE | REJECT | COMMENT), `payload` (modified text or feedback string).
* Action: Updates the state using `graph.update_state()` and resumes execution if approved.


* `POST /projects/{id}/resume`:
* Action: Triggers `graph.stream(..., config=thread_config)` to continue from a pause.



### 4.3 Real-Time Stream

* `GET /ws/projects/{id}` (WebSocket) or `GET /stream/{id}` (SSE):
* Push JSON events: `{"type": "log", "agent": "PM", "message": "Generating Epic 1..."}`, `{"type": "state_change", "step": "review_epics"}`.



---

## 5. Agent Orchestration Logic (LangGraph)

Define the graph topology. The system must use **conditional edges** for human-in-the-loop flows.

### 5.1 Graph Nodes

1. **ResearchNode:**
* **Input:** `user_request`
* **Tools:** Tavily Search / OpenAI Web Search.
* **Output:** Updates `research_notes` in state.


2. **EpicGenNode:**
* **Input:** `user_request`, `research_notes`
* **Model:** GPT-4o.
* **Output:** Generates structured JSON (List of Epics). Updates `epics`.


3. **HumanReviewNode (Logic, not AI):**
* **Behavior:** A "passthrough" node that acts as a breakpoint.
* **LangGraph Config:** `interrupt_before=["HumanReviewNode"]` or usage of conditional edges that route to `END` until state changes to "APPROVED".


4. **StoryGenNode:**
* **Input:** `epics`, `selected_epic_id`
* **Output:** Generates User Stories. Updates `stories`.


5. **SpecGenNode:**
* **Input:** `stories`, `selected_story_id`
* **Output:** Technical Spec (Markdown + Mermaid). Updates `spec`.


6. **CoderNode:**
* **Input:** `spec`
* **Tools:** `FileSystem` (Virtual or Sandbox).
* **Output:** Generates code files. Updates `code_files`.


7. **ValidationNode:**
* **Input:** `code_files`
* **Tools:** `PytestRunner`, `Linter`.
* **Output:** Updates `validation_report`.
* **Logic:** If pass -> End. If fail -> Route back to **CoderNode** (with max retry limit).



### 5.2 Conditional Routing (The "Controller")

* **Epic Review Router:** Checks `state["approval_status"]`.
* If "APPROVED" → Go to `StoryGenNode`.
* If "REJECTED" → Go back to `EpicGenNode` (with feedback in context).
* If "PENDING" → Stop (Wait for API trigger).



---

## 6. Detailed Agent Specifications

Each agent requires a strict system prompt and structured output format (Pydantic).

### 6.1 Product Manager (PM) Agent

* **Role:** Requirements Analyst.
* **Task:** Convert vague requests into Epics/Stories.
* **Key Instruction:** "You must prioritize business value. Assign 'T-Shirt' sizing estimates. Identify dependencies."
* **Output Schema:**
```python
class Epic(BaseModel):
    id: str
    title: str
    goal: str
    priority: Literal["P0", "P1", "P2"]
    dependencies: List[str]

```



### 6.2 Architect Agent

* **Role:** Technical Lead.
* **Task:** Convert User Story into Spec.
* **Key Instruction:** "Think in systems. Define API contracts (OpenAPI). Draw Mermaid diagrams for data flow."
* **Output Schema:** Markdown string containing sections: Overview, API Schema, DB Schema, Implementation Plan.

### 6.3 Developer (SDE) Agent

* **Role:** Senior Python Engineer.
* **Task:** Implement the Spec.
* **Tools:** `write_file(path, content)`, `read_file(path)`.
* **Key Instruction:** "Follow the folder structure. Do not hallucinate imports. Write pytest-compatible tests matching the acceptance criteria."

---

## 7. Tooling & Sandbox Layer

### 7.1 File System Interface (MCP-style)

Do not write directly to the host OS. Use a sandboxed directory (e.g., `/tmp/projects/{run_id}`).

* `write_file`: Writes content to the target path.
* `read_file`: Reads content.
* `list_dir`: Maps the project tree.

### 7.2 Validation Runner

A wrapper around `subprocess`.

* **Command:** `pytest /tmp/projects/{run_id} --json-report`
* **Parsing:** Parse the JSON report to identify specific test failures and feed them back to the SDE Agent.

---

## 8. Observability (Langfuse)

* **Initialize:** `langfuse_handler = CallbackHandler(...)`
* **Integration:** Pass this handler to every LangChain invocation (`invoke`, `stream`).
* **Tagging:** Add metadata to traces: `{"project_id": "...", "stage": "EpicGen"}`.
* **Feedback:** When a user approves/rejects via API, send a "Score" to Langfuse to track model performance.