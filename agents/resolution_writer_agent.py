"""
resolution_writer_agent.py
--------------------------
Agent 3: Resolution Writer Agent
- Drafts a professional customer-ready response
- Uses ONLY retrieved policy evidence
"""

import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from config import (
    RESOLUTION_WRITER_PROMPT,
    LLM_MODEL,
    LLM_TEMPERATURE,
    GROQ_API_KEY,
)


class ResolutionWriterAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            groq_api_key=GROQ_API_KEY,
        )
        self.name = "Resolution Writer Agent"

    def _format_policies(self, relevant_policies: list) -> str:
        if not relevant_policies:
            return "No relevant policy found."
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
        order_context: dict,
        issue_type: str,
        relevant_policies: list,
        policy_found: bool,
    ) -> dict:
        print(f"\n{'='*50}")
        print(f"✍️  [{self.name}] Drafting resolution...")

        if not policy_found or not relevant_policies:
            print("   ⚠️  No policy found — returning safe abstention response")
            return {
                "decision"        : "needs_escalation",
                "rationale"       : "No relevant policy found in the knowledge base.",
                "customer_response": (
                    "Thank you for reaching out to ShopEase support. "
                    "I don't have that information in our current policy documentation. "
                    "Please contact our support team directly via chat or phone "
                    "(Mon-Sat, 9 AM to 9 PM IST) for further assistance."
                ),
                "citations_used"  : [],
                "next_steps"      : "Escalate to a human support agent.",
            }

        formatted_policies = self._format_policies(relevant_policies)

        prompt = RESOLUTION_WRITER_PROMPT.format(
            ticket=ticket,
            order_context=json.dumps(order_context, indent=2),
            issue_type=issue_type,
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

        print(f"   📋 Decision  : {result.get('decision', 'unknown').upper()}")
        print(f"   📝 Rationale : {result.get('rationale', '')[:100]}...")
        print(f"   🔖 Citations : {len(result.get('citations_used', []))} used")

        return result