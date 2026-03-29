"""
main.py
-------
Entry point for the ShopEase Support Resolution Agent.
Runs the full 4-agent pipeline on 3 sample test tickets.
"""

from pipelines.support_pipeline import SupportPipeline


def main():
    # Initialize the pipeline (loads all 4 agents)
    pipeline = SupportPipeline()

    # ─────────────────────────────────────────────────────
    # TEST TICKET 1: Standard refund — damaged item
    # Expected: APPROVE with citations
    # ─────────────────────────────────────────────────────
    print("\n\n📦 TEST 1 — Damaged Item Refund Request")
    ticket_1 = (
        "I received my order yesterday but the product arrived completely "
        "damaged. The box was crushed and the item inside is broken. "
        "I want a full refund immediately."
    )
    order_context_1 = {
        "order_date"       : "2026-03-20",
        "delivery_date"    : "2026-03-27",
        "item_category"    : "electronics",
        "fulfillment_type" : "first-party",
        "shipping_region"  : "Maharashtra",
        "order_status"     : "delivered",
        "payment_method"   : "credit_card",
    }
    pipeline.run(ticket_1, order_context_1)

    # ─────────────────────────────────────────────────────
    # TEST TICKET 2: Perishable item arrived spoiled
    # Expected: APPROVE with 6-hour deadline citation
    # ─────────────────────────────────────────────────────
    print("\n\n🍎 TEST 2 — Perishable Item Arrived Spoiled")
    ticket_2 = (
        "I ordered fresh strawberries and they arrived completely rotten. "
        "The packaging was also leaking. I want a refund for this order."
    )
    order_context_2 = {
        "order_date"       : "2026-03-28",
        "delivery_date"    : "2026-03-29",
        "item_category"    : "perishable",
        "fulfillment_type" : "first-party",
        "shipping_region"  : "Karnataka",
        "order_status"     : "delivered",
        "payment_method"   : "upi",
    }
    pipeline.run(ticket_2, order_context_2)

    # ─────────────────────────────────────────────────────
    # TEST TICKET 3: Ambiguous ticket — missing info
    # Expected: CLARIFYING QUESTIONS returned
    # ─────────────────────────────────────────────────────
    print("\n\n❓ TEST 3 — Ambiguous Ticket (Missing Info)")
    ticket_3 = (
        "I want to return my item and get a refund."
    )
    order_context_3 = {
        "order_date"       : "2026-03-15",
        "delivery_date"    : None,
        "item_category"    : None,
        "fulfillment_type" : None,
        "shipping_region"  : None,
        "order_status"     : "shipped",
        "payment_method"   : None,
    }
    pipeline.run(ticket_3, order_context_3)


if __name__ == "__main__":
    main()