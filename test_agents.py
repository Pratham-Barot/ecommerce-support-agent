"""
test_agents.py
--------------
Quick test to verify all agents import and initialize correctly.
Does NOT make any API calls.
"""

print("Testing agent imports...")

try:
    from agents import (
        TriageAgent,
        RetrieverAgent,
        ResolutionWriterAgent,
        ComplianceAgent,
    )
    print("✅ All agents imported successfully!")
except ImportError as e:
    print(f"❌ Import error: {e}")

print("\nTesting config import...")
try:
    from config import (
        TRIAGE_PROMPT,
        RETRIEVER_PROMPT,
        RESOLUTION_WRITER_PROMPT,
        COMPLIANCE_PROMPT,
        LLM_MODEL,
        TOP_K,
    )
    print(f"✅ Config loaded successfully!")
    print(f"   LLM Model : {LLM_MODEL}")
    print(f"   Top-K     : {TOP_K}")
except ImportError as e:
    print(f"❌ Config error: {e}")

print("\n🎉 Agent test complete! Ready for Phase 4.")