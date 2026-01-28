from typing import TypedDict, List, Dict, Any

# Partial state update returned by this node
class StoryStateUpdate(TypedDict):
    stories: List[Dict[str, Any]]