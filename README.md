# 🛒 ShopEase — E-commerce Support Resolution Agent

> A production-grade multi-agent AI system that resolves customer support tickets
> using RAG (Retrieval-Augmented Generation) — grounded strictly in policy documents
> with zero hallucination tolerance.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-0.3.7-green?style=flat-square)
![Groq](https://img.shields.io/badge/Groq-llama--3.3--70b-orange?style=flat-square)
![FAISS](https://img.shields.io/badge/Vector_DB-FAISS-purple?style=flat-square)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red?style=flat-square)

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/ecommerce-support-agent.git
cd ecommerce-support-agent

# 2. Setup
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install
pip install -r requirements.txt
pip install langchain-groq

# 4. Add API key → .env file
GROQ_API_KEY=your_groq_api_key_here

# 5. Build vector store
python ingest.py

# 6. Launch UI
streamlit run app.py
```

> 🔑 Free Groq API key: https://console.groq.com

---

## 🏗️ Architecture

```
Customer Ticket + Order Context (JSON)
              ↓
    ┌─────────────────────┐
    │   [1] Triage Agent  │  Classifies issue type
    │                     │  Asks clarifying questions if needed
    └──────────┬──────────┘
               ↓
    ┌─────────────────────────┐
    │ [2] Policy Retriever    │  Queries FAISS vector store
    │     Agent               │  Returns top-5 chunks + citations
    └──────────┬──────────────┘
               ↓
    ┌─────────────────────────┐
    │ [3] Resolution Writer   │  Drafts customer-ready response
    │     Agent               │  Uses ONLY retrieved evidence
    └──────────┬──────────────┘
               ↓
    ┌─────────────────────────┐
    │ [4] Compliance / Safety │  Checks citations, tone,
    │     Agent               │  policy violations, data leakage
    └──────────┬──────────────┘
               ↓
    Final Structured Output
```

---

## 📁 Project Structure

```
ecommerce-support-agent/
├── app.py                         ← Streamlit UI (run this)
├── main.py                        ← CLI — 3 sample tickets
├── ingest.py                      ← RAG pipeline (load→chunk→embed→store)
├── config.py                      ← Settings + all agent prompts
├── requirements.txt
├── .env                           ← API keys (never committed)
│
├── data/                          ← 12 synthetic policy documents
│   ├── returns_and_refunds.txt
│   ├── cancellations.txt
│   ├── shipping_and_delivery.txt
│   ├── promotions_and_coupons.txt
│   ├── disputes.txt
│   ├── regional_policies.txt
│   ├── marketplace_seller_policy.txt
│   ├── final_sale_policy.txt
│   ├── hygiene_and_perishables.txt
│   ├── payment_and_fraud.txt
│   ├── loyalty_and_rewards.txt
│   └── customer_rights_policy.txt
│
├── vector_store/                  ← FAISS index (auto-generated)
│
├── agents/
│   ├── triage_agent.py
│   ├── retriever_agent.py
│   ├── resolution_writer_agent.py
│   └── compliance_agent.py
│
├── pipelines/
│   └── support_pipeline.py        ← Orchestrates all 4 agents
│
└── evaluation/
    ├── test_tickets.json          ← 20 evaluation tickets
    └── eval_runner.py             ← Automated scoring
```

---

## 🤖 Agent Details

| # | Agent | Responsibility |
|---|-------|----------------|
| 1 | **Triage Agent** | Classifies issue (refund/shipping/payment etc.), identifies missing fields, asks ≤3 clarifying questions |
| 2 | **Policy Retriever** | Embeds query, retrieves top-5 FAISS chunks, filters relevant sections with citations |
| 3 | **Resolution Writer** | Drafts customer-ready response using only retrieved evidence — no hallucination |
| 4 | **Compliance Agent** | Reviews for unsupported claims, missing citations, policy violations, sensitive data |

---

## 📊 RAG Pipeline

| Component | Choice | Reason |
|-----------|--------|--------|
| Embeddings | `all-MiniLM-L6-v2` | Free, CPU-only, no API key, strong on support text |
| Vector Store | FAISS | Fully local, fast, no server needed |
| Chunk Size | 400 tokens | One full policy section per chunk |
| Overlap | 50 tokens | Prevents rules being cut at boundaries |
| Top-K | 5 | Balances recall vs noise |
| LLM | `llama-3.3-70b-versatile` (Groq) | Free tier, fast, strong reasoning |
| Temperature | 0.0 | Deterministic — reduces hallucination |

---

## 📋 Output Format

```json
{
  "status": "resolved",
  "issue_type": "refund",
  "confidence": "high",
  "decision": "approve",
  "rationale": "Item arrived damaged — full refund per policy",
  "citations": [
    "Returns And Refunds | chunk_0066 | Section: 5. FULL REFUND CONDITIONS",
    "Disputes | chunk_0012 | Section: 2. DAMAGED ITEM"
  ],
  "customer_response": "Dear customer...",
  "next_steps": "Process full refund after photo evidence submitted.",
  "compliance_approved": true,
  "compliance_notes": "All claims backed by citations. Tone professional."
}
```

---

## 📈 Evaluation Results

| Metric | Score |
|--------|-------|
| Decision Accuracy | 65.0% |
| Citation Coverage | 70.0% |
| **Abstention Accuracy** | **100.0%** |
| Compliance Pass Rate | 80.0% |

Test set: 20 tickets — 8 standard · 6 exception · 3 conflict · 3 not-in-policy

---

## 🛡️ Anti-Hallucination Controls

1. Evidence-only prompts — agents cannot use information outside retrieved chunks
2. Compliance agent — blocks unsupported claims, forces rewrite
3. Safe abstention — escalates when no policy found, never guesses
4. Temperature = 0.0 — deterministic, no creative fabrication
5. Structured JSON output — enforces consistent, parseable format
6. Citation requirement — every claim needs doc + chunk ID

---

## 📚 Policy Documents

All 12 documents are synthetic, authored March 27–29, 2026:

| Document | Covers |
|----------|--------|
| `returns_and_refunds.txt` | 30-day return window, eligibility, refund conditions |
| `cancellations.txt` | 1-hour cancellation window, flash sale orders |
| `shipping_and_delivery.txt` | Shipping types, lost in transit, late delivery |
| `promotions_and_coupons.txt` | Coupon rules, cashback, bank offers |
| `disputes.txt` | Damaged / wrong / missing item resolution |
| `regional_policies.txt` | State-wise restrictions, COD availability |
| `marketplace_seller_policy.txt` | Seller vs first-party, Buyer Protection |
| `final_sale_policy.txt` | Non-returnable items and exception cases |
| `hygiene_and_perishables.txt` | Hygiene items, perishables, 6-hour rule |
| `payment_and_fraud.txt` | Payment methods, fraud detection, chargebacks |
| `loyalty_and_rewards.txt` | Points, tier system, Premium membership |
| `customer_rights_policy.txt` | Grievance process, data rights, timelines |

---

## ⚠️ Known Failure Modes

1. Retriever sometimes pulls semantically similar but contextually irrelevant chunks
2. LLM occasionally confuses `deny` vs `needs_escalation` on edge cases
3. Compliance agent can over-flag valid citations
4. No conversation memory — each ticket is fully stateless

---

## 🔮 Future Improvements

- Metadata-filtered retrieval for better precision
- Pydantic validation on all agent outputs
- Conversation memory for multi-turn clarification
- Hybrid search (BM25 + semantic)
- Fine-tune embeddings on support domain text
- Deploy to Streamlit Cloud

---

## 📄 Built For

Purple Merit Technologies — AI/ML Engineer Intern Assessment 2 — March 2026
