"""Spec Generation Node - Generates comprehensive technical specifications for user stories."""
import asyncio
import json
import os
import re
from typing import Dict, Any

# Use direct Google Generative AI SDK (more reliable than LangChain wrapper)
import google.generativeai as genai

from app.core.state import AgentState
from app.core.config import settings
from app.agents.spec.prompts import SPEC_SYSTEM_PROMPT, SPEC_USER_PROMPT_TEMPLATE
from app.agents.spec.schema import SpecGenerationOutput
from app.agents.spec.mermaid import generate_default_sequence_diagram, generate_default_er_diagram
from app.agents.spec.state import update_spec


async def spec_gen_node(state: AgentState) -> Dict[str, Any]:
    """
    Generates a comprehensive technical specification for the selected Story using Google Gemini.
    Uses direct Google Generative AI SDK with JSON mode for reliable structured output.
    
    The spec includes:
    - Overview & goals
    - Functional requirements mapped to acceptance criteria
    - API contracts (if applicable)
    - Data model changes (if applicable)
    - Security considerations
    - Error handling strategy
    - Observability plan
    - Test plan
    - Implementation plan
    - Mermaid diagrams (sequence, ER)
    """
    # 0. Security Check
    api_key = os.getenv("GEMINI_API_KEY") or settings.gemini_api_key
    if not api_key:
        raise ValueError("CRITICAL: GEMINI_API_KEY is missing from environment variables.")

    # 1. Extract Context
    selected_story_id = state.get("selected_story_id")
    stories = state.get("stories", [])
    target_story = next((s for s in stories if s.get("id") == selected_story_id), None)
    
    if not target_story:
        print(f"⚠️ Error: Story ID {selected_story_id} not found in state.")
        return {"spec": None, "approval_status": "PENDING"}

    # Get epic context
    selected_epic_id = state.get("selected_epic_id")
    epics = state.get("epics", [])
    target_epic = next((e for e in epics if e.get("id") == selected_epic_id), None)
    
    epic_title = target_epic.get("title", "") if target_epic else ""
    epic_id = target_epic.get("id", "") if target_epic else ""

    research_notes = state.get("research_notes") or "No research provided."
    human_feedback = state.get("human_feedback")
    project_context = state.get("user_request", "")

    # 2. Format Acceptance Criteria
    acceptance_criteria = target_story.get("acceptance_criteria", [])
    ac_text = ""
    if acceptance_criteria:
        for idx, ac in enumerate(acceptance_criteria, 1):
            scenario = ac.get("scenario", f"Scenario {idx}")
            given = ac.get("given", "")
            when = ac.get("when", "")
            then = ac.get("then", "")
            ac_text += f"\n{idx}. {scenario}\n   Given: {given}\n   When: {when}\n   Then: {then}\n"
    else:
        ac_text = "No acceptance criteria provided."

    # 3. Format Edge Cases
    edge_cases = target_story.get("edge_cases", [])
    edge_cases_text = "\n".join([f"- {ec}" for ec in edge_cases]) if edge_cases else "No edge cases specified."

    # 4. Format NFRs
    nfrs = target_story.get("non_functional_requirements", [])
    nfrs_text = "\n".join([f"- {nfr}" for nfr in nfrs]) if nfrs else "No non-functional requirements specified."

    # 5. Format Dependencies
    dependencies = target_story.get("dependencies", [])
    deps_text = ", ".join(dependencies) if dependencies else "No dependencies."

    # 6. Format Prompt
    user_prompt = SPEC_USER_PROMPT_TEMPLATE.format(
        story_id=target_story.get("id", ""),
        story_title=target_story.get("title", ""),
        story_statement=target_story.get("statement", ""),
        epic_id=epic_id,
        epic_title=epic_title,
        acceptance_criteria=ac_text,
        edge_cases=edge_cases_text,
        non_functional_requirements=nfrs_text,
        story_dependencies=deps_text,
        project_context=project_context,
        research_notes=research_notes,
        human_feedback=human_feedback or "No additional feedback provided."
    )

    full_prompt = f"{SPEC_SYSTEM_PROMPT}\n\n{user_prompt}\n\nOutput the response as valid JSON matching this schema:\n{SpecGenerationOutput.model_json_schema()}"

    # 7. Initialize Gemini with JSON mode
    try:
        genai.configure(api_key=api_key)
        
        # Try available models (similar to epic and story agents)
        model_candidates = [
            "models/gemini-2.5-flash",
            "models/gemini-2.5-pro",
            "models/gemini-2.0-flash",
            "models/gemini-1.5-pro",
        ]
        
        llm_model = None
        for candidate in model_candidates:
            try:
                llm_model = genai.GenerativeModel(
                    candidate,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0,
                        response_mime_type="application/json",
                    )
                )
                print(f"✅ Using Gemini model: {candidate}")
                break
            except Exception as e:
                print(f"⚠️ Failed to initialize {candidate}: {e}")
                continue
        
        if not llm_model:
            raise Exception("Could not initialize any Gemini model")
        
        # 8. Generate spec
        response = await asyncio.to_thread(
            lambda: llm_model.generate_content(full_prompt)
        )
        
        # 9. Parse JSON response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        # Parse JSON
        try:
            output_data = json.loads(response_text)
        except json.JSONDecodeError as e:
            # Try to extract JSON from the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                output_data = json.loads(json_match.group())
            else:
                raise Exception(f"Failed to parse JSON response: {e}")
        
        # 10. Validate and parse output
        output = SpecGenerationOutput(**output_data)
        
        # 11. Ensure Mermaid diagrams exist (generate defaults if missing)
        if not output.sequence_diagram or output.sequence_diagram.strip() == "":
            output.sequence_diagram = generate_default_sequence_diagram(target_story.get("title", ""))
        
        if not output.er_diagram or output.er_diagram.strip() == "":
            # Only add ER diagram if there are data model changes
            if output.data_model_changes:
                output.er_diagram = generate_default_er_diagram()
            else:
                output.er_diagram = None
        
        # 12. Convert Pydantic model to dict
        spec_dict = output.model_dump()
        
        # 13. Update state with spec and set approval status to PENDING
        return update_spec(state, spec_dict)
        
    except Exception as e:
        print(f"❌ Gemini API Error: {str(e)}")
        raise e
