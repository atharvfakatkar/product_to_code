"""Test script for the complete workflow API."""
import asyncio
import json
import requests
from typing import Dict, Any


def test_complete_workflow():
    """Test the complete workflow from product request to zip export."""
    
    base_url = "http://localhost:8000"
    
    # 1. Start workflow
    print("🚀 Starting workflow...")
    workflow_request = {
        "product_request": "I want a simple REST API for managing tasks with CRUD operations. It should use FastAPI and include input validation.",
        "project_id": "test-project-123"
    }
    
    try:
        response = requests.post(
            f"{base_url}/workflow/start",
            json=workflow_request,
            timeout=600  # 10 minute timeout for full workflow
        )
        response.raise_for_status()
        
        workflow_result = response.json()
        print(f"✅ Workflow completed: {workflow_result['status']}")
        print(f"   Project ID: {workflow_result['project_id']}")
        
        state = workflow_result['state']
        
        # Display summary
        print("\n📊 Workflow Summary:")
        print(f"   - Research Notes: {'✅' if state.get('research_notes') else '❌'}")
        print(f"   - Epics Generated: {len(state.get('epics', []))}")
        print(f"   - Stories Generated: {len(state.get('stories', []))}")
        print(f"   - Spec Generated: {'✅' if state.get('spec') else '❌'}")
        print(f"   - Code Files Generated: {len(state.get('code_files', {}))}")
        print(f"   - Validation: {'✅ PASSED' if state.get('validation_report', {}).get('success') else '❌ FAILED'}")
        
        # 2. Export as Markdown
        print("\n📄 Exporting Markdown documentation...")
        md_response = requests.post(
            f"{base_url}/workflow/export/markdown",
            json=state,
            timeout=30
        )
        md_response.raise_for_status()
        md_result = md_response.json()
        print(f"✅ Markdown exported ({len(md_result['content'])} characters)")
        
        # Save markdown to file
        with open("test_export_documentation.md", "w", encoding="utf-8") as f:
            f.write(md_result['content'])
        print("   Saved to: test_export_documentation.md")
        
        # 3. Export as ZIP
        print("\n📦 Exporting ZIP file...")
        zip_response = requests.post(
            f"{base_url}/workflow/export/zip",
            json=state,
            timeout=60,
            stream=True
        )
        zip_response.raise_for_status()
        
        # Save zip file
        zip_filename = f"test_export_{workflow_result['project_id']}.zip"
        with open(zip_filename, "wb") as f:
            for chunk in zip_response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ ZIP exported ({len(open(zip_filename, 'rb').read())} bytes)")
        print(f"   Saved to: {zip_filename}")
        
        print("\n" + "=" * 80)
        print("✅ Complete workflow test successful!")
        print("=" * 80)
        
    except requests.exceptions.RequestException as e:
        print(f"❌ API request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"   Response: {e.response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("=" * 80)
    print("Testing Complete Workflow API")
    print("=" * 80)
    print("\n⚠️  Make sure the FastAPI server is running:")
    print("   uvicorn app.main:app --reload")
    print("\n" + "=" * 80 + "\n")
    
    test_complete_workflow()
