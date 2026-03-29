"""
support_pipeline.py
-------------------
Phase 4: Agent Orchestration
Connects all 4 agents into one pipeline.
Takes a ticket + order context and returns
a fully structured, compliance-approved resolution.
"""

import json
import os
from datetime import datetime

from agents.triage_agent import TriageAgent
from agents.retriever_agent import RetrieverAgent
from agents.resolution_writer_agent import ResolutionWriterAgent
from agents.compliance_agent import ComplianceAgent
from config import OUTPUTS_DIR


class SupportPipeline:
    def __init__(self):
        print("\n🚀 Initializing ShopEase Support Pipeline...")
        print("   Loading all agents...")

        self.triage_agent    = TriageAgent()
        self.retriever_agent = RetrieverAgent()
        self.writer_agent    = ResolutionWriterAgent()
        self.compliance_agent = ComplianceAgent()

        print("   ✅ All 4 agents initialized successfully!")

    def run(self, ticket: str, order_context: dict) -> dict:
        """
        Runs the full 4-agent pipeline on a single ticket.

        Args:
            ticket        : Free-form customer complaint text
            order_context : Structured dict with order details

        Returns:
            final_output  : Complete structured resolution
        """

        print("\n" + "=" * 60)
        print("  📨 NEW TICKET RECEIVED")
        print("=" * 60)
        print(f"  Ticket : {ticket[:100]}...")
        print("=" * 60)

        # ── AGENT 1: Triage ───────────────────────────────────
        triage_result = self.triage_agent.run(
            ticket=ticket,
            order_context=order_context,
        )

        # If clarifying questions needed, return them immediately
        if triage_result.get("clarifying_questions"):
            print("\n❓ Clarifying questions required before resolution.")
            final_output = {
                "status"                : "needs_clarification",
                "issue_type"            : triage_result.get("issue_type"),
                "confidence"            : triage_result.get("confidence"),
                "summary"               : triage_result.get("summary"),
                "clarifying_questions"  : triage_result.get("clarifying_questions"),
                "decision"              : "pending",
                "rationale"             : "Cannot resolve without additional information.",
                "citations"             : [],
                "customer_response"     : self._format_clarifying_questions(
                                            triage_result["clarifying_questions"]
                                          ),
                "next_steps"            : "Wait for customer to answer clarifying questions.",
                "compliance_approved"   : None,
                "compliance_notes"      : "Not reviewed — awaiting customer info.",
            }
            self._save_output(final_output, ticket)
            self._print_final_output(final_output)
            return final_output

        # ── AGENT 2: Policy Retriever ─────────────────────────
        retriever_result = self.retriever_agent.run(
            summary=triage_result.get("summary", ticket),
            issue_type=triage_result.get("issue_type", "other"),
        )

        relevant_policies = retriever_result.get("relevant_policies", [])
        policy_found      = retriever_result.get("policy_found", False)

        # ── AGENT 3: Resolution Writer ────────────────────────
        resolution = self.writer_agent.run(
            ticket=ticket,
            order_context=order_context,
            issue_type=triage_result.get("issue_type", "other"),
            relevant_policies=relevant_policies,
            policy_found=policy_found,
        )

        # ── AGENT 4: Compliance Agent ─────────────────────────
        compliance_result = self.compliance_agent.run(
            ticket=ticket,
            resolution=resolution,
            relevant_policies=relevant_policies,
        )

        # Use corrected response if compliance flagged issues
        final_customer_response = compliance_result.get(
            "corrected_response",
            resolution.get("customer_response", ""),
        )

        # ── Build Final Output ────────────────────────────────
        final_output = {
            "status"              : "resolved",
            "issue_type"          : triage_result.get("issue_type"),
            "confidence"          : triage_result.get("confidence"),
            "summary"             : triage_result.get("summary"),
            "clarifying_questions": [],
            "decision"            : resolution.get("decision"),
            "rationale"           : resolution.get("rationale"),
            "citations"           : resolution.get("citations_used", []),
            "customer_response"   : final_customer_response,
            "next_steps"          : resolution.get("next_steps"),
            "compliance_approved" : compliance_result.get("approved"),
            "compliance_notes"    : compliance_result.get("compliance_notes"),
        }

        # Save and print
        self._save_output(final_output, ticket)
        self._print_final_output(final_output)

        return final_output

    def _format_clarifying_questions(self, questions: list) -> str:
        """Formats clarifying questions into a customer-ready message."""
        msg = (
            "Thank you for contacting ShopEase support! "
            "To help resolve your issue, we need a bit more information:\n\n"
        )
        for i, q in enumerate(questions, 1):
            msg += f"{i}. {q}\n"
        msg += "\nPlease reply with the above details and we will assist you promptly."
        return msg

    def _print_final_output(self, output: dict) -> None:
        """Prints the final output in a clean readable format."""
        print("\n" + "=" * 60)
        print("  📋 FINAL RESOLUTION OUTPUT")
        print("=" * 60)
        print(f"  Status       : {output.get('status', '').upper()}")
        print(f"  Issue Type   : {output.get('issue_type', '').upper()}")
        print(f"  Confidence   : {output.get('confidence', '')}")
        print(f"  Decision     : {output.get('decision', '').upper()}")
        print(f"  Compliance   : {'✅ APPROVED' if output.get('compliance_approved') else '⚠️ FLAGGED/CORRECTED'}")
        print("-" * 60)
        print(f"  Summary      : {output.get('summary', '')}")
        print("-" * 60)
        print(f"  Rationale    : {output.get('rationale', '')}")
        print("-" * 60)
        print("  Citations    :")
        for citation in output.get("citations", []):
            print(f"    📌 {citation}")
        print("-" * 60)
        print("  Customer Response:")
        print(f"\n{output.get('customer_response', '')}\n")
        print("-" * 60)
        print(f"  Next Steps   : {output.get('next_steps', '')}")
        print("=" * 60)

    def _save_output(self, output: dict, ticket: str) -> None:
        """Saves the output to a JSON file in outputs/ folder."""
        os.makedirs(OUTPUTS_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"{OUTPUTS_DIR}resolution_{timestamp}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(
                {"ticket": ticket, "resolution": output},
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"\n💾 Output saved to: {filename}")