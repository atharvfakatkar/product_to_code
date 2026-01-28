from typing import List, Literal
from pydantic import BaseModel, Field

# 1. Define the innermost dependency first
class AcceptanceCriterion(BaseModel):
    """A single Gherkin-style acceptance criterion."""
    scenario: str = Field(..., description="Short title of the scenario")
    given: str = Field(..., description="The initial context (Given...)")
    when: str = Field(..., description="The action taken (When...)")
    then: str = Field(..., description="The expected outcome (Then...)")

# 2. Define the main object
class UserStory(BaseModel):
    """A detailed user story object."""
    id: str = Field(..., description="Unique identifier (e.g., US-101)")
    epic_id: str = Field(..., description="The ID of the parent Epic")
    title: str = Field(..., description="Concise title for the story")
    statement: str = Field(..., description="The standard story format: As a [role], I want [feature], so that [benefit]")
    
    # Explicitly describe the list content
    acceptance_criteria: List[AcceptanceCriterion] = Field(
        ..., 
        description="List of Gherkin scenarios (Given/When/Then) that define when this story is done."
    )
    
    edge_cases: List[str] = Field(
        ..., 
        description="List of specific failure modes, boundary conditions, or error states to handle."
    )
    
    non_functional_requirements: List[str] = Field(
        default_factory=list, 
        description="List of performance, security, or compliance requirements."
    )
    
    # Gemini handles String enums better than Literals in some SDK versions, 
    # but we'll try Literal with a clear description first.
    estimate: str = Field(
        ..., 
        description="T-Shirt size estimation: 'XS', 'S', 'M', 'L', or 'XL'"
    )
    
    estimate_rationale: str = Field(..., description="One sentence explaining why this size was chosen.")
    dependencies: List[str] = Field(
        default_factory=list, 
        description="List of IDs of other stories or systems this depends on."
    )

# 3. Define the container list
class StoryList(BaseModel):
    """A container for the list of generated user stories."""
    stories: List[UserStory] = Field(
        ..., 
        description="The collection of User Story objects generated for the Epic."
    )