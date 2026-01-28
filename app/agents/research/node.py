"""ResearchNode: LangGraph node for conducting market and technical research."""
from typing import Dict, Any

# Use direct Google Generative AI SDK (langchain wrapper uses deprecated v1beta API)
import google.generativeai as genai

from ...core.config import settings
from ...core.state import AgentState
from ...tools.search import search_tool
from .prompts import RESEARCH_SYSTEM_PROMPT, RESEARCH_USER_PROMPT_TEMPLATE
from .state import update_research_notes


async def research_node(state: AgentState) -> Dict[str, Any]:
    """ResearchNode: Conducts web research and synthesizes findings.
    
    This node:
    1. Takes user_request from state
    2. Uses search tools to find market competitors, technical best practices, and security guidelines
    3. Synthesizes findings using LLM
    4. Updates research_notes in state
    
    Args:
        state: Current AgentState containing user_request
        
    Returns:
        Dictionary with updated research_notes
    """
    user_request = state.get("user_request", "")
    
    if not user_request:
        return update_research_notes(
            state,
            "Error: No user_request found in state. Cannot conduct research.",
        )

    # Initialize LLM
    if not settings.gemini_api_key:
        return update_research_notes(
            state,
            "Error: Gemini API key not configured. Cannot synthesize research findings.",
        )

    # Initialize LLM using direct Google Generative AI SDK
    # LangChain wrapper uses v1beta API which doesn't support newer models
    model_name = settings.gemini_model
    
    try:
        genai.configure(api_key=settings.gemini_api_key)
        # Use models from the available list (gemini-2.5-flash, gemini-2.5-pro, etc.)
        # Try with "models/" prefix first as that's what the API expects
        model_candidates = [
            f"models/gemini-2.5-flash",  # Fastest, cheapest
            f"models/gemini-2.5-pro",    # More capable
            f"models/gemini-2.0-flash",  # Alternative
            f"models/{model_name}",      # User preference
            model_name,                  # Without prefix
        ]
        
        llm_model = None
        last_error = None
        for candidate in model_candidates:
            try:
                llm_model = genai.GenerativeModel(
                    candidate,
                    generation_config=genai.types.GenerationConfig(
                        temperature=settings.gemini_temperature
                    )
                )
                print(f"✅ Using Gemini model: {candidate}")
                break
            except Exception as e:
                last_error = str(e)
                continue
        
        if not llm_model:
            return update_research_notes(
                state,
                f"Error: Could not initialize Gemini model. Tried: {model_candidates}. Last error: {last_error}",
            )
        
        if not llm_model:
            return update_research_notes(
                state,
                "Error: Could not initialize Gemini model. Please check your API key.",
            )
    except Exception as e:
        return update_research_notes(
            state,
            f"Error: Failed to configure Gemini API. Error: {str(e)}",
        )

    # Conduct searches in parallel
    market_results = await search_tool.search_market_competitors(user_request)
    technical_results = await search_tool.search_technical_best_practices(user_request)
    security_results = await search_tool.search_security_guidelines(user_request)

    # Format search results for LLM
    search_context = _format_search_results(
        market_results, technical_results, security_results
    )

    # Synthesize research notes using LLM
    prompt_text = (
        RESEARCH_SYSTEM_PROMPT + "\n\n"
        + RESEARCH_USER_PROMPT_TEMPLATE.format(user_request=user_request)
        + "\n\nSearch Results:\n"
        + search_context
    )

    try:
        # Use direct SDK (synchronous, but we're in async context)
        import asyncio
        response = await asyncio.to_thread(
            lambda: llm_model.generate_content(prompt_text)
        )
        research_notes = response.text
    except Exception as e:
        research_notes = (
            f"Error during research synthesis: {str(e)}\n\n"
            f"Raw search results:\n{search_context}"
        )

    # Update state
    return update_research_notes(state, research_notes)


def _format_search_results(
    market_results: list[Dict[str, Any]],
    technical_results: list[Dict[str, Any]],
    security_results: list[Dict[str, Any]],
) -> str:
    """Format search results into a readable context string for the LLM."""
    sections = []

    if market_results:
        sections.append("## Market Competitors & Alternatives")
        for result in market_results[:5]:  # Limit to top 5
            sections.append(
                f"- **{result.get('title', 'Untitled')}**\n"
                f"  URL: {result.get('url', 'N/A')}\n"
                f"  {result.get('content', '')[:200]}...\n"
            )

    if technical_results:
        sections.append("\n## Technical Best Practices")
        for result in technical_results[:5]:
            sections.append(
                f"- **{result.get('title', 'Untitled')}**\n"
                f"  URL: {result.get('url', 'N/A')}\n"
                f"  {result.get('content', '')[:200]}...\n"
            )

    if security_results:
        sections.append("\n## Security Guidelines")
        for result in security_results[:5]:
            sections.append(
                f"- **{result.get('title', 'Untitled')}**\n"
                f"  URL: {result.get('url', 'N/A')}\n"
                f"  {result.get('content', '')[:200]}...\n"
            )

    if not sections:
        return "No search results found. Please proceed with general knowledge."

    return "\n".join(sections)

