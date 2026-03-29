"""
compliance_agent.py
-------------------
Agent 4: Compliance / Safety Agent
- Reviews the drafted resolution
- Checks citations, unsupported claims, policy violations
- Approves or forces a rewrite
"""

import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from config import (
    COMPLIANCE_PROMPT,
    LLM_MODEL,
    LLM_TEMPERATURE,
    GROQ_API_KEY,
)


class ComplianceAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            groq_api_key=GROQ_API_KEY,
        )
        self.name = "Compliance / Safety Agent"

    def _format_policies(self, relevant_policies: list) -> str:
        if not relevant_policies:
            return "No policy excerpts available."
        formatted = []
        for i, policy in enumerate(relevant_policies):
            formatted.append(
                f"[Policy {i+1}]\n"
                f"Citation : {policy['citation']}\n"
                f"Content  : {policy['content']}\n"
            )
        return "\n---\n".join(formatted)

    def run(
        self,
        ticket: str,
        resolution: dict,
        relevant_policies: list,
    ) -> dict:
        print(f"\n{'='*50}")
        print(f"🛡️  [{self.name}] Reviewing resolution for compliance...")

        formatted_policies = self._format_policies(relevant_policies)
        resolution_str     = json.dumps(resolution, indent=2)

        prompt = COMPLIANCE_PROMPT.format(
            ticket=ticket,
            resolution=resolution_str,
            relevant_policies=formatted_policies,
        )

        response   = self.llm.invoke([HumanMessage(content=prompt)])
        raw_output = response.content.strip()

        try:
            result = json.loads(raw_output)
        except json.JSONDecodeError:
            start  = raw_output.find("{")
            end    = raw_output.rfind("}") + 1
            result = json.loads(raw_output[start:end])

        if result.get("approved"):
            print(f"   ✅ Resolution APPROVED by compliance")
        else:
            print(f"   ⚠️  Resolution FLAGGED — rewrite triggered")
            for issue in result.get("issues_found", []):
                print(f"      ❌ Issue: {issue}")

        print(f"   📋 Compliance Notes: {result.get('compliance_notes', '')}")

        return result