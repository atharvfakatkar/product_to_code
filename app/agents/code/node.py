"""Code Generation Node - Generates production-ready code from approved specs."""
import asyncio
import json
import os
import re
from typing import Dict, Any

# Use direct Google Generative AI SDK (more reliable than LangChain wrapper)
import google.generativeai as genai

from app.core.state import AgentState
from app.core.config import settings
from app.agents.code.prompts import CODE_SYSTEM_PROMPT, CODE_USER_PROMPT_TEMPLATE
from app.agents.code.schema import CodeGenerationOutput
from app.agents.code.state import update_code_files


async def code_gen_node(state: AgentState) -> Dict[str, Any]:
    """
    Generates production-ready code from an approved spec using Google Gemini.
    Uses direct Google Generative AI SDK with JSON mode for reliable structured output.
    
    This node:
    1. Checks that spec is approved
    2. Extracts story and spec context
    3. Generates code files following the implementation plan
    4. Updates code_files in state
    """
    # 0. Security Check
    api_key = os.getenv("GEMINI_API_KEY") or settings.gemini_api_key
    if not api_key:
        raise ValueError("CRITICAL: GEMINI_API_KEY is missing from environment variables.")

    # 1. Check approval status
    approval_status = state.get("approval_status", "PENDING")
    if approval_status != "APPROVED":
        print(f"⚠️ Warning: Spec approval status is '{approval_status}'. Code generation requires APPROVED status.")
        return {"code_files": state.get("code_files", {})}

    # 2. Extract Context
    spec = state.get("spec")
    if not spec:
        print("⚠️ Error: No spec found in state. Cannot generate code without a spec.")
        return {"code_files": state.get("code_files", {})}

    selected_story_id = state.get("selected_story_id")
    stories = state.get("stories", [])
    target_story = next((s for s in stories if s.get("id") == selected_story_id), None)
    
    if not target_story:
        print(f"⚠️ Error: Story ID {selected_story_id} not found in state.")
        return {"code_files": state.get("code_files", {})}

    research_notes = state.get("research_notes") or "No research provided."
    project_context = state.get("user_request", "")

    # 3. Format Acceptance Criteria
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

    # 4. Format Spec Sections
    spec_overview = spec.get("overview", "")
    spec_goals = "\n".join([f"- {g}" for g in spec.get("goals", [])])
    spec_summary = f"{spec_overview}\n\nGoals:\n{spec_goals}\n\n{spec.get('summary', '')}"

    # 5. Format Implementation Plan
    impl_plan = spec.get("implementation_plan", [])
    impl_plan_text = ""
    if impl_plan:
        for file_plan in impl_plan:
            impl_plan_text += f"\n- [{file_plan.get('operation', 'CREATE')}] {file_plan.get('path', '')}\n  {file_plan.get('description', '')}\n"
    else:
        impl_plan_text = "No implementation plan provided."

    # 6. Format API Contracts
    api_contracts = spec.get("api_contracts", [])
    api_text = ""
    if api_contracts:
        for contract in api_contracts:
            api_text += f"\n{contract.get('method', 'N/A')} {contract.get('path', 'N/A')}\n"
            api_text += f"  Description: {contract.get('description', '')}\n"
            if contract.get('request_body'):
                api_text += f"  Request: {json.dumps(contract.get('request_body'), indent=2)}\n"
            if contract.get('response_body'):
                api_text += f"  Response: {json.dumps(contract.get('response_body'), indent=2)}\n"
            api_text += "\n"
    else:
        api_text = "No API contracts specified."

    # 7. Format Data Model Changes
    data_changes = spec.get("data_model_changes", [])
    data_text = ""
    if data_changes:
        for change in data_changes:
            data_text += f"\n{change.get('operation', 'N/A')}: {change.get('table_name', 'N/A')}\n"
            data_text += f"  {change.get('description', '')}\n"
            fields = change.get('fields', [])
            if fields:
                data_text += "  Fields:\n"
                for field in fields:
                    data_text += f"    - {field.get('name', '')}: {field.get('type', '')}\n"
            data_text += "\n"
    else:
        data_text = "No data model changes specified."

    # 8. Format Security Requirements
    security = spec.get("security_considerations", [])
    security_text = ""
    if security:
        for sec in security:
            security_text += f"\n[{sec.get('category', 'N/A')}] {sec.get('description', '')}\n"
            impl_notes = sec.get('implementation_notes')
            if impl_notes:
                security_text += f"  Implementation: {impl_notes}\n"
    else:
        security_text = "No specific security requirements."

    # 9. Format Error Handling
    error_handling = spec.get("error_handling_strategy", [])
    error_text = ""
    if error_handling:
        for err in error_handling:
            error_text += f"\n{err.get('error_type', 'N/A')}: {err.get('handling_approach', '')}\n"
            if err.get('http_status_code'):
                error_text += f"  HTTP Status: {err.get('http_status_code')}\n"
    else:
        error_text = "Standard error handling."

    # 10. Format Observability Plan
    observability = spec.get("observability_plan", [])
    obs_text = ""
    if observability:
        for obs in observability:
            obs_text += f"\n[{obs.get('type', 'N/A')}] {obs.get('name', '')}\n"
            obs_text += f"  {obs.get('description', '')}\n"
    else:
        obs_text = "Basic logging."

    # 11. Format Test Plan
    test_plan = spec.get("test_plan", [])
    test_text = ""
    if test_plan:
        for test in test_plan:
            test_text += f"\n[{test.get('test_type', 'N/A')}] {test.get('test_name', '')}\n"
            test_text += f"  Description: {test.get('description', '')}\n"
            ac_id = test.get('acceptance_criterion_id')
            if ac_id:
                test_text += f"  Maps to AC: {ac_id}\n"
    else:
        test_text = "Generate tests based on acceptance criteria."

    # 12. Format Prompt
    user_prompt = CODE_USER_PROMPT_TEMPLATE.format(
        story_id=target_story.get("id", ""),
        story_title=target_story.get("title", ""),
        story_statement=target_story.get("statement", ""),
        acceptance_criteria=ac_text,
        spec_summary=spec_summary,
        implementation_plan=impl_plan_text,
        api_contracts=api_text,
        data_model_changes=data_text,
        security_requirements=security_text,
        error_handling=error_text,
        observability_plan=obs_text,
        test_plan=test_text,
        project_context=project_context,
        research_notes=research_notes
    )

    full_prompt = f"{CODE_SYSTEM_PROMPT}\n\n{user_prompt}\n\nOutput the response as valid JSON matching this schema:\n{CodeGenerationOutput.model_json_schema()}"

    # 13. Initialize Gemini with JSON mode
    try:
        genai.configure(api_key=api_key)
        
        # Try available models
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
        
        # 14. Generate code
        print("🔨 Generating code files...")
        response = await asyncio.to_thread(
            lambda: llm_model.generate_content(full_prompt)
        )
        
        # 15. Parse JSON response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        # Parse JSON with robust error handling
        output_data = None
        
        # Try direct parsing first
        try:
            output_data = json.loads(response_text)
        except json.JSONDecodeError as e:
            error_pos = getattr(e, 'pos', None)
            error_msg = str(e)
            print(f"⚠️ JSON parse error: {error_msg}")
            if error_pos:
                print(f"   Error at position {error_pos}")
                # Show context around error
                start = max(0, error_pos - 50)
                end = min(len(response_text), error_pos + 50)
                print(f"   Context: ...{response_text[start:end]}...")
            
            # Try to extract JSON object from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_candidate = json_match.group()
                try:
                    output_data = json.loads(json_candidate)
                except json.JSONDecodeError as e2:
                    # The issue is likely unescaped control characters in string values
                    # Since we're using response_mime_type="application/json", 
                    # Gemini should escape them, but sometimes it doesn't
                    # We'll try to manually fix common cases
                    try:
                        # Use a simple heuristic: find and fix unescaped control chars in strings
                        # This is not perfect but handles common cases
                        lines = json_candidate.split('\n')
                        fixed_lines = []
                        in_string = False
                        escape_next = False
                        
                        for line in lines:
                            fixed_line = ""
                            i = 0
                            while i < len(line):
                                char = line[i]
                                
                                if escape_next:
                                    fixed_line += char
                                    escape_next = False
                                elif char == '\\':
                                    fixed_line += char
                                    escape_next = True
                                elif char == '"' and (i == 0 or line[i-1] != '\\'):
                                    in_string = not in_string
                                    fixed_line += char
                                elif in_string and char in ['\n', '\r', '\t']:
                                    # Escape control character in string
                                    if char == '\n':
                                        fixed_line += '\\n'
                                    elif char == '\r':
                                        fixed_line += '\\r'
                                    elif char == '\t':
                                        fixed_line += '\\t'
                                else:
                                    fixed_line += char
                                
                                i += 1
                            
                            fixed_lines.append(fixed_line)
                        
                        fixed_json = '\n'.join(fixed_lines)
                        output_data = json.loads(fixed_json)
                        print("✅ Fixed JSON by escaping control characters")
                    except Exception as e3:
                        # If all else fails, provide detailed error
                        print(f"❌ All JSON parsing attempts failed. Last error: {str(e3)}")
                        print(f"   Response preview (first 1000 chars):\n{response_text[:1000]}")
                        raise Exception(
                            f"Failed to parse JSON response after multiple attempts.\n"
                            f"Original error: {error_msg}\n"
                            f"Extracted JSON error: {str(e2)}\n"
                            f"Fixed JSON error: {str(e3)}\n"
                            f"The response may contain invalid control characters that need manual fixing."
                        )
            else:
                raise Exception(f"Could not extract JSON object from response. Error: {error_msg}")
        
        if output_data is None:
            raise Exception("Failed to parse JSON response - output_data is None")
        
        # 16. Validate and parse output
        output = CodeGenerationOutput(**output_data)
        
        # 17. Convert to code_files dict format
        code_files_dict = {}
        for file in output.files:
            code_files_dict[file.path] = file.content
        
        # 18. Update state
        print(f"✅ Generated {len(output.files)} code files")
        return update_code_files(state, code_files_dict, output)
        
    except Exception as e:
        print(f"❌ Gemini API Error: {str(e)}")
        raise e
