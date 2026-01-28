import asyncio
import json
import os
import re
from typing import Dict, Any

# Use direct Google Generative AI SDK (more reliable than LangChain wrapper)
import google.generativeai as genai

from app.core.state import AgentState
from app.core.config import settings
from app.agents.story.prompts import STORY_GENERATION_PROMPT
from app.agents.story.schema import StoryList

async def story_gen_node(state: AgentState) -> Dict[str, Any]:
    """
    Generates User Stories for the selected Epic using Google Gemini.
    Uses direct Google Generative AI SDK with JSON mode for reliable structured output.
    """
    # 0. Security Check
    api_key = os.getenv("GEMINI_API_KEY") or settings.gemini_api_key
    if not api_key:
        raise ValueError("CRITICAL: GEMINI_API_KEY is missing from environment variables.")

    # 1. Extract Context
    selected_epic_id = state.get("selected_epic_id")
    epics = state.get("epics", [])
    target_epic = next((e for e in epics if e["id"] == selected_epic_id), None)
    
    if not target_epic:
        print(f"⚠️ Error: Epic ID {selected_epic_id} not found in state.")
        return {"stories": []}

    research_notes = state.get("research_notes") or "No research provided."
    human_feedback = state.get("human_feedback")
    
    # 2. Format Prompt
    system_prompt = STORY_GENERATION_PROMPT.format(
        epic_title=target_epic.get("title", ""),
        epic_id=target_epic.get("id", ""),
        epic_goal=target_epic.get("goal", ""),
        project_context=state.get("user_request", ""),
        research_notes=research_notes
    )

    user_message_content = "Generate stories for this Epic."
    if human_feedback:
        user_message_content += f"\n\nIMPORTANT REFINEMENT REQUEST: {human_feedback}"

    # Combine system prompt and user message
    full_prompt = f"{system_prompt}\n\n{user_message_content}\n\nOutput the response as valid JSON matching this schema:\n{StoryList.model_json_schema()}"

    # 3. Initialize Gemini with JSON mode
    try:
        genai.configure(api_key=api_key)
        
        # Try available models (similar to epic agent)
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
        
        # 4. Generate stories
        response = await asyncio.to_thread(
            lambda: llm_model.generate_content(full_prompt)
        )
        
        # 5. Parse JSON response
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
        
        # 6. Validate and parse output
        output = StoryList(**output_data)
        
        # 7. Convert Pydantic models to dicts
        stories_dict = [story.model_dump() for story in output.stories]
        
        return {"stories": stories_dict}
        
    except Exception as e:
        print(f"❌ Gemini API Error: {str(e)}")
        raise e