# ShopEase E-commerce Support Resolution Agent
## Short Write-Up — AI/ML Engineer Intern Assessment (Assessment 2)
**Submitted by:** Pratham Barot| **Date:** March 2026

---

### Institution & Data Sources
All 12 policy documents are synthetic, authored specifically for this
assessment covering: returns & refunds, cancellations, shipping & delivery,
promotions & coupons, disputes, regional policies, marketplace seller policy,
final sale policy, hygiene & perishables, payment & fraud, loyalty & rewards,
and customer rights. Documents authored March 27–29, 2026.

---

### Architecture Overview

The system follows a 4-agent sequential pipeline built with LangChain and Groq:

1. **Triage Agent** — Classifies the issue type (refund/shipping/payment etc.),
identifies missing fields, and asks up to 3 clarifying questions before proceeding.

2. **Policy Retriever Agent** — Embeds the query using `all-MiniLM-L6-v2`
(sentence-transformers), retrieves top-5 chunks from a FAISS vector store,
then uses the LLM to filter and select only directly relevant policy sections
with formatted citations (doc title + chunk ID + section heading).

3. **Resolution Writer Agent** — Drafts a structured customer-ready response
using strictly the retrieved policy evidence. Explicit prompt rules enforce
evidence-only generation and safe abstention when no policy applies.

4. **Compliance / Safety Agent** — Reviews every draft for unsupported claims,
missing citations, policy violations, and sensitive data leakage. Can force a
rewrite or trigger escalation.

---

### Chunking & Retrieval Choices

| Choice | Value | Tradeoff |
|--------|-------|----------|
| Chunk size | 400 tokens | Large enough to capture a full policy section; small enough for precise retrieval |
| Overlap | 50 tokens | Prevents rules from being cut at chunk boundaries |
| Embeddings | all-MiniLM-L6-v2 | Free and fast; tradeoff is lower accuracy vs larger models |
| Vector store | FAISS | Fully local, no server; tradeoff is no metadata filtering |
| Top-K | 5 | Balances recall vs noise in retrieved chunks |

---

### Prompts & Agent Roles (High Level)

All prompts enforce:
- **JSON-only output** (no markdown, no preamble)
- **Citation requirement** on every policy claim
- **Explicit don't-know behavior** ("I don't have that information...")
- **Structured decision fields** (approve/deny/partial/needs_escalation)

Each agent prompt includes the rule: *"Output ONLY the JSON object.
No extra text. No markdown. No code blocks."* — this is the primary
mechanism preventing hallucination and ensuring parseable outputs.

---

### Evaluation Summary

| Metric | Score |
|--------|-------|
| Decision Accuracy | 65.0% |
| Citation Coverage | 70.0% |
| Abstention Accuracy | 100.0% |
| Compliance Pass Rate | 80.0% |

**Key failure modes identified:**
1. Retriever pulls semantically similar but contextually irrelevant chunks
   (e.g., hygiene policy retrieved for general refund queries)
2. LLM occasionally confuses deny vs needs_escalation on edge cases
3. Compliance agent over-flags valid citations, causing unnecessary rewrites

**Next improvements:**
- Add metadata filtering to retriever (filter by document category)
- Add Pydantic output validation to enforce schema strictly
- Upgrade embeddings to `all-mpnet-base-v2` for better precision
- Add rule-based fallback for simple deny/approve decisions