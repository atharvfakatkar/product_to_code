"""EpicGenNode: LangGraph node for generating prioritized epics from product requests."""
import json
from typing import Dict, Any

import google.generativeai as genai

from ...core.config import settings
from ...core.state import AgentState
from .prompts import PM_SYSTEM_PROMPT, PM_USER_PROMPT_TEMPLATE
from .schema import EpicGenerationOutput
from .mermaid import generate_epic_dependency_diagram, validate_epic_dependencies
from .state import update_epics_with_mermaid


async def epic_gen_node(state: AgentState) -> Dict[str, Any]:
    """EpicGenNode: Generates prioritized epics from product request and research.
    
    This node:
    1. Takes user_request and research_notes from state
    2. Optionally takes human_feedback/constraints for regeneration
    3. Uses Gemini to generate structured epics
    4. Validates dependencies
    5. Generates Mermaid dependency diagram
    6. Updates epics in state
    
    Args:
        state: Current AgentState containing user_request and research_notes
        
    Returns:
        Dictionary with updated epics
    """
    user_request = state.get("user_request", "")
    research_notes = state.get("research_notes") or "No research notes available."
    human_feedback = state.get("human_feedback") or ""
    
    if not user_request:
        return update_epics(
            state,
            [{
                "id": "ERROR",
                "title": "Error: No user_request found",
                "goal": "Cannot generate epics without a product request",
                "priority": "P0",
                "priority_reasoning": "Critical error",
                "dependencies": [],
                "in_scope": [],
                "out_of_scope": [],
                "risks": [],
                "assumptions": [],
                "open_questions": [],
                "success_metrics": [],
                "acceptance_signals": [],
            }]
        )

    # Initialize Gemini
    if not settings.gemini_api_key:
        return update_epics(
            state,
            [{
                "id": "ERROR",
                "title": "Error: Gemini API key not configured",
                "goal": "Cannot generate epics without LLM",
                "priority": "P0",
                "priority_reasoning": "Configuration error",
                "dependencies": [],
                "in_scope": [],
                "out_of_scope": [],
                "risks": [],
                "assumptions": [],
                "open_questions": [],
                "success_metrics": [],
                "acceptance_signals": [],
            }]
        )

    try:
        genai.configure(api_key=settings.gemini_api_key)
        
        # Try available models
        model_candidates = [
            "models/gemini-2.5-flash",
            "models/gemini-2.5-pro",
            "models/gemini-2.0-flash",
        ]
        
        llm_model = None
        for candidate in model_candidates:
            try:
                llm_model = genai.GenerativeModel(
                    candidate,
                    generation_config=genai.types.GenerationConfig(
                        temperature=settings.gemini_temperature,
                        response_mime_type="application/json",
                    )
                )
                break
            except:
                continue
        
        if not llm_model:
            raise Exception("Could not initialize any Gemini model")
        
        # Build prompt
        constraints = human_feedback if human_feedback else "No additional constraints."
        
        prompt = PM_USER_PROMPT_TEMPLATE.format(
            user_request=user_request,
            research_notes=research_notes,
            constraints=constraints,
        )
        
        full_prompt = f"{PM_SYSTEM_PROMPT}\n\n{prompt}\n\nOutput the response as valid JSON matching this schema:\n{EpicGenerationOutput.model_json_schema()}"
        
        # Generate epics
        import asyncio
        response = await asyncio.to_thread(
            lambda: llm_model.generate_content(full_prompt)
        )
        
        # Parse JSON response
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
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                output_data = json.loads(json_match.group())
            else:
                raise Exception(f"Failed to parse JSON response: {e}")
        
        # Validate and parse output
        output = EpicGenerationOutput(**output_data)
        
        # Convert Pydantic models to dicts
        epics_dict = [epic.model_dump() for epic in output.epics]
        
        # Validate dependencies
        dep_errors = validate_epic_dependencies(epics_dict)
        if dep_errors:
            print(f"Warning: Dependency validation errors: {dep_errors}")
        
        # Generate or use provided Mermaid diagram
        mermaid_diagram = output.mermaid_diagram
        if not mermaid_diagram or mermaid_diagram.strip() == "":
            mermaid_diagram = generate_epic_dependency_diagram(epics_dict)
        
        # Update state
        return update_epics_with_mermaid(state, epics_dict, mermaid_diagram)
        
    except Exception as e:
        error_epic = {
            "id": "ERROR",
            "title": f"Error during epic generation: {str(e)}",
            "goal": "Failed to generate epics",
            "priority": "P0",
            "priority_reasoning": "Critical error",
            "dependencies": [],
            "in_scope": [],
            "out_of_scope": [],
            "risks": [str(e)],
            "assumptions": [],
            "open_questions": [],
            "success_metrics": [],
            "acceptance_signals": [],
        }
        return update_epics(state, [error_epic])

