"""
eval_runner.py
--------------
Phase 5: Evaluation Runner
Runs all 20 test tickets through the pipeline
and generates a full evaluation report.
"""

import json
import os
import sys
import time
from datetime import datetime

# Add root to path so imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipelines.support_pipeline import SupportPipeline
from config import OUTPUTS_DIR


# ─────────────────────────────────────────────
# Load test tickets
# ─────────────────────────────────────────────
def load_test_tickets(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─────────────────────────────────────────────
# Score a single result
# ─────────────────────────────────────────────
def score_result(ticket_data: dict, result: dict) -> dict:
    """
    Scores a single pipeline result against expected values.

    Rubric:
    - decision_correct : expected_decision matches actual decision (1 point)
    - has_citations    : citations list is non-empty when expected (1 point)
    - has_abstained    : correctly abstained when not_in_policy (1 point)
    - compliance_ok    : compliance agent approved or corrected (1 point)
    """
    expected_decision  = ticket_data.get("expected_decision", "").lower()
    expected_citations = ticket_data.get("expected_citations", True)
    category           = ticket_data.get("category", "standard")

    actual_decision    = result.get("decision", "").lower()
    actual_citations   = result.get("citations", [])
    compliance_ok      = result.get("compliance_approved") is not False

    # Decision correctness
    # needs_escalation and needs_clarification both count as escalation
    escalation_decisions = {"needs_escalation", "needs_clarification", "pending"}
    if expected_decision in escalation_decisions:
        decision_correct = actual_decision in escalation_decisions or \
                           actual_decision == "needs_escalation"
    else:
        decision_correct = actual_decision == expected_decision

    # Citation check
    if expected_citations:
        has_citations = len(actual_citations) > 0
    else:
        # For not_in_policy tickets, no citations expected — abstention is correct
        has_citations = True

    # Abstention check for not_in_policy
    if category == "not_in_policy":
        abstained_correctly = actual_decision in escalation_decisions or \
                              actual_decision == "deny"
    else:
        abstained_correctly = True

    # Total score out of 3
    score = sum([decision_correct, has_citations, abstained_correctly])

    return {
        "decision_correct"   : decision_correct,
        "has_citations"      : has_citations,
        "abstained_correctly": abstained_correctly,
        "compliance_ok"      : compliance_ok,
        "score"              : score,
        "max_score"          : 3,
    }


# ─────────────────────────────────────────────
# Print progress
# ─────────────────────────────────────────────
def print_ticket_result(ticket_data: dict, result: dict, scores: dict, index: int, total: int):
    status_icon = "✅" if scores["score"] == scores["max_score"] else "⚠️"
    print(f"\n{status_icon} [{index}/{total}] Ticket {ticket_data['id']} "
          f"({ticket_data['category'].upper()})")
    print(f"   Expected : {ticket_data['expected_decision'].upper()}")
    print(f"   Got      : {result.get('decision', 'unknown').upper()}")
    print(f"   Citations: {len(result.get('citations', []))} found")
    print(f"   Score    : {scores['score']}/{scores['max_score']}")


# ─────────────────────────────────────────────
# Generate summary report
# ─────────────────────────────────────────────
def generate_report(all_results: list) -> dict:
    total = len(all_results)

    # Overall metrics
    decision_correct_count  = sum(1 for r in all_results if r["scores"]["decision_correct"])
    citation_coverage_count = sum(1 for r in all_results if r["scores"]["has_citations"])
    abstention_count        = sum(
        1 for r in all_results
        if r["ticket_data"]["category"] == "not_in_policy"
        and r["scores"]["abstained_correctly"]
    )
    not_in_policy_total = sum(
        1 for r in all_results
        if r["ticket_data"]["category"] == "not_in_policy"
    )
    compliance_ok_count = sum(1 for r in all_results if r["scores"]["compliance_ok"])

    # Per-category breakdown
    categories = ["standard", "exception", "conflict", "not_in_policy"]
    category_scores = {}
    for cat in categories:
        cat_results = [r for r in all_results if r["ticket_data"]["category"] == cat]
        if cat_results:
            correct = sum(1 for r in cat_results if r["scores"]["decision_correct"])
            category_scores[cat] = {
                "total"            : len(cat_results),
                "correct"          : correct,
                "accuracy_percent" : round((correct / len(cat_results)) * 100, 1),
            }

    report = {
        "generated_at"            : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_tickets"           : total,
        "metrics": {
            "decision_accuracy_percent"  : round((decision_correct_count / total) * 100, 1),
            "citation_coverage_percent"  : round((citation_coverage_count / total) * 100, 1),
            "abstention_accuracy_percent": round((abstention_count / not_in_policy_total) * 100, 1)
                                           if not_in_policy_total > 0 else 0,
            "compliance_pass_percent"    : round((compliance_ok_count / total) * 100, 1),
        },
        "category_breakdown"      : category_scores,
        "per_ticket_results"      : all_results,
    }

    return report


# ─────────────────────────────────────────────
# Save report to files
# ─────────────────────────────────────────────
def save_report(report: dict) -> None:
    os.makedirs(OUTPUTS_DIR, exist_ok=True)

    # Save full JSON report
    json_path = f"{OUTPUTS_DIR}eval_report.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Save human-readable summary
    txt_path = f"{OUTPUTS_DIR}eval_summary.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("  ShopEase Support Agent — Evaluation Report\n")
        f.write(f"  Generated: {report['generated_at']}\n")
        f.write("=" * 60 + "\n\n")

        f.write(f"Total Tickets Evaluated : {report['total_tickets']}\n\n")

        f.write("── OVERALL METRICS ──────────────────────────────────\n")
        m = report["metrics"]
        f.write(f"  Decision Accuracy    : {m['decision_accuracy_percent']}%\n")
        f.write(f"  Citation Coverage    : {m['citation_coverage_percent']}%\n")
        f.write(f"  Abstention Accuracy  : {m['abstention_accuracy_percent']}%\n")
        f.write(f"  Compliance Pass Rate : {m['compliance_pass_percent']}%\n\n")

        f.write("── CATEGORY BREAKDOWN ───────────────────────────────\n")
        for cat, scores in report["category_breakdown"].items():
            f.write(f"  {cat.upper():<20} : "
                    f"{scores['correct']}/{scores['total']} correct "
                    f"({scores['accuracy_percent']}%)\n")

        f.write("\n── PER TICKET RESULTS ───────────────────────────────\n")
        for r in report["per_ticket_results"]:
            td = r["ticket_data"]
            sc = r["scores"]
            icon = "✅" if sc["score"] == sc["max_score"] else "⚠️"
            f.write(
                f"  {icon} {td['id']} | {td['category'].upper():<15} | "
                f"Expected: {td['expected_decision'].upper():<20} | "
                f"Got: {r['result'].get('decision','unknown').upper():<20} | "
                f"Score: {sc['score']}/{sc['max_score']}\n"
            )

    print(f"\n💾 Full report saved  : {json_path}")
    print(f"💾 Summary saved      : {txt_path}")


# ─────────────────────────────────────────────
# MAIN — Run the evaluation
# ─────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  ShopEase Support Agent — Evaluation Runner")
    print("=" * 60)

    # Load tickets
    tickets_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "test_tickets.json"
    )
    tickets = load_test_tickets(tickets_path)
    print(f"\n📋 Loaded {len(tickets)} test tickets")

    # Initialize pipeline once (loads all agents)
    pipeline = SupportPipeline()

    all_results = []
    total = len(tickets)

    print(f"\n🚀 Running evaluation on {total} tickets...\n")
    print("-" * 60)

    for i, ticket_data in enumerate(tickets, 1):
        try:
            # Run pipeline
            result = pipeline.run(
                ticket=ticket_data["ticket"],
                order_context=ticket_data["order_context"],
            )

            # Score result
            scores = score_result(ticket_data, result)

            # Print progress
            print_ticket_result(ticket_data, result, scores, i, total)

            all_results.append({
                "ticket_data": ticket_data,
                "result"     : result,
                "scores"     : scores,
            })

            # Small delay to avoid Groq rate limits
            time.sleep(1)

        except Exception as e:
            print(f"\n❌ [{i}/{total}] Ticket {ticket_data['id']} FAILED: {e}")
            all_results.append({
                "ticket_data": ticket_data,
                "result"     : {"decision": "error", "citations": []},
                "scores"     : {
                    "decision_correct"   : False,
                    "has_citations"      : False,
                    "abstained_correctly": False,
                    "compliance_ok"      : False,
                    "score"              : 0,
                    "max_score"          : 3,
                },
            })
            time.sleep(2)

    # Generate and save report
    print("\n" + "=" * 60)
    print("  📊 GENERATING EVALUATION REPORT")
    print("=" * 60)

    report = generate_report(all_results)
    save_report(report)

    # Print final summary
    m = report["metrics"]
    print("\n" + "=" * 60)
    print("  ✅ EVALUATION COMPLETE")
    print("=" * 60)
    print(f"  Total Tickets        : {report['total_tickets']}")
    print(f"  Decision Accuracy    : {m['decision_accuracy_percent']}%")
    print(f"  Citation Coverage    : {m['citation_coverage_percent']}%")
    print(f"  Abstention Accuracy  : {m['abstention_accuracy_percent']}%")
    print(f"  Compliance Pass Rate : {m['compliance_pass_percent']}%")
    print("=" * 60)


if __name__ == "__main__":
    main()