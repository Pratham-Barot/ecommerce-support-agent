"""
triage_agent.py
---------------
Agent 1: Triage Agent
- Reads the customer ticket and order context
- Classifies the issue type
- Identifies missing information
- Asks clarifying questions if needed
"""

import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from config import TRIAGE_PROMPT, LLM_MODEL, LLM_TEMPERATURE, GROQ_API_KEY


class TriageAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            groq_api_key=GROQ_API_KEY,
        )
        self.name = "Triage Agent"

    def run(self, ticket: str, order_context: dict) -> dict:
        print(f"\n{'='*50}")
        print(f"🔍 [{self.name}] Analyzing ticket...")

        prompt = TRIAGE_PROMPT.format(
            ticket=ticket,
            order_context=json.dumps(order_context, indent=2),
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        raw_output = response.content.strip()

        try:
            result = json.loads(raw_output)
        except json.JSONDecodeError:
            start = raw_output.find("{")
            end = raw_output.rfind("}") + 1
            result = json.loads(raw_output[start:end])

        print(f"   📋 Issue Type  : {result.get('issue_type', 'unknown').upper()}")
        print(f"   📊 Confidence  : {result.get('confidence', 'unknown')}")
        print(f"   📝 Summary     : {result.get('summary', '')}")

        if result.get("clarifying_questions"):
            print(f"   ❓ Clarifying Questions:")
            for q in result["clarifying_questions"]:
                print(f"      - {q}")
        else:
            print(f"   ✅ No clarifying questions needed")

        return result