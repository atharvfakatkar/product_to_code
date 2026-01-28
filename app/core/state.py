# app/core/state.py
from typing_extensions import TypedDict, List, Dict, Any, Optional, Literal

class AgentState(TypedDict):
    project_id: str
    user_request: str
    
    # Artifacts
    research_notes: Optional[str]
    epics: List[Dict[str, Any]]        
    selected_epic_id: Optional[str]    
    stories: List[Dict[str, Any]]      
    selected_story_id: Optional[str]   
    spec: Optional[Dict[str, Any]]     
    code_files: Dict[str, str]         
    
    # Validation & Feedback
    validation_report: Optional[Dict[str, Any]]
    human_feedback: Optional[str]      
    approval_status: str               # "PENDING", "APPROVED", "REJECTED"