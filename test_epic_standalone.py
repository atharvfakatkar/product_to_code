"""Standalone test script for Epic Generation Agent."""
import asyncio
import json
from app.agents.epic.node import epic_gen_node
from app.core.state import AgentState

async def main():
    # Initialize AgentState with product request and research notes
    state: AgentState = {
        "project_id": "test-project-123",
        "user_request": "I want a ride-sharing app for dog walkers",
        "research_notes": """
## Market Analysis
- Competitors: Rover, Wag, PetBacker
- Market trends: Growing demand for pet care services
- Key features: GPS tracking, scheduling, payment processing

## Technical Best Practices
- Use microservices architecture
- RESTful API design
- Real-time location tracking
- Secure payment processing

## Security Considerations
- OWASP guidelines for authentication
- PCI DSS compliance for payments
- Data encryption in transit and at rest
        """,
        "epics": [],
        "selected_epic_id": None,
        "stories": [],
        "selected_story_id": None,
        "spec": None,
        "code_files": {},
        "validation_report": None,
        "human_feedback": None,
        "approval_status": "PENDING",
    }

    print("🚀 Starting Epic Generation Agent...")
    print(f"📝 Product Request: {state['user_request']}\n")
    print("📊 Research Notes Available: Yes\n")

    # Run the epic generation node
    result = await epic_gen_node(state)

    # Display results
    print("=" * 80)
    print("GENERATED EPICS:")
    print("=" * 80)
    
    epics = result.get("epics", [])
    print(f"\n✅ Generated {len(epics)} epics\n")
    
    for epic in epics:
        print(f"📦 {epic.get('id', 'N/A')}: {epic.get('title', 'Untitled')}")
        print(f"   Priority: {epic.get('priority', 'N/A')} - {epic.get('priority_reasoning', 'No reasoning')}")
        print(f"   Goal: {epic.get('goal', 'No goal')}")
        
        deps = epic.get('dependencies', [])
        if deps:
            print(f"   Dependencies: {', '.join(deps)}")
        
        in_scope = epic.get('in_scope', [])
        if in_scope:
            print(f"   In-scope: {', '.join(in_scope[:3])}{'...' if len(in_scope) > 3 else ''}")
        
        print()
    
    # Display Mermaid diagram if available
    if epics and "_mermaid_diagram" in epics[0]:
        print("=" * 80)
        print("MERMAID DEPENDENCY DIAGRAM:")
        print("=" * 80)
        print(epics[0].get("_mermaid_diagram", "No diagram"))
        print("=" * 80)
    
    # Display summary
    print("\n" + "=" * 80)
    print("EPIC SUMMARY:")
    print("=" * 80)
    p0_count = sum(1 for e in epics if e.get('priority') == 'P0')
    p1_count = sum(1 for e in epics if e.get('priority') == 'P1')
    p2_count = sum(1 for e in epics if e.get('priority') == 'P2')
    print(f"P0 (Critical): {p0_count}")
    print(f"P1 (High): {p1_count}")
    print(f"P2 (Medium): {p2_count}")
    print("=" * 80)
    
    print("\n✅ Epic Generation completed successfully!")
    print("📋 Epics are ready for review and approval")

if __name__ == "__main__":
    asyncio.run(main())

