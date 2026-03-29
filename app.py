"""
app.py
------
ShopEase Support Resolution Agent — Streamlit UI
Light warm-grey theme with vibrant multi-color accents.
"""

import json
import time
import threading
import streamlit as st
from pipelines.support_pipeline import SupportPipeline

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ShopEase Support Agent",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg-page:     #eceef2;
    --bg-card:     #ffffff;
    --bg-input:    #f4f5f7;
    --bg-sidebar:  #f9fafb;

    --blue:        #2563eb;
    --blue-lt:     #eff6ff;
    --blue-bd:     #bfdbfe;

    --green:       #059669;
    --green-lt:    #ecfdf5;
    --green-bd:    #a7f3d0;

    --orange:      #ea580c;
    --orange-lt:   #fff7ed;
    --orange-bd:   #fed7aa;

    --purple:      #7c3aed;
    --purple-lt:   #f5f3ff;
    --purple-bd:   #ddd6fe;

    --red:         #dc2626;
    --red-lt:      #fef2f2;
    --red-bd:      #fecaca;

    --teal:        #0891b2;
    --teal-lt:     #ecfeff;
    --teal-bd:     #a5f3fc;

    --pink:        #db2777;
    --pink-lt:     #fdf2f8;
    --pink-bd:     #fbcfe8;

    --text-dark:   #111827;
    --text-mid:    #374151;
    --text-soft:   #6b7280;
    --text-muted:  #9ca3af;

    --border:      #e5e7eb;
    --border-str:  #d1d5db;
    --sh-sm:       0 1px 3px rgba(0,0,0,0.07),0 1px 2px rgba(0,0,0,0.04);
    --sh-md:       0 4px 16px rgba(0,0,0,0.07),0 2px 6px rgba(0,0,0,0.04);
    --sh-lg:       0 10px 40px rgba(0,0,0,0.09),0 4px 12px rgba(0,0,0,0.05);
    --r-sm:  8px;
    --r-md: 12px;
    --r-lg: 18px;
    --r-xl: 24px;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: var(--bg-page) !important;
    color: var(--text-dark) !important;
}
.main .block-container {
    padding: 1.8rem 2.2rem 3rem;
    max-width: 1280px;
}
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Hero ── */
.hero {
    background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 45%, #0891b2 100%);
    border-radius: var(--r-xl);
    padding: 2.8rem 3rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
    box-shadow: var(--sh-lg);
}
.hero::before {
    content:'';position:absolute;top:-80px;right:-80px;
    width:300px;height:300px;
    background:radial-gradient(circle,rgba(255,255,255,0.13) 0%,transparent 65%);
    border-radius:50%;pointer-events:none;
}
.hero::after {
    content:'';position:absolute;bottom:-50px;left:25%;
    width:220px;height:220px;
    background:radial-gradient(circle,rgba(255,255,255,0.07) 0%,transparent 65%);
    border-radius:50%;pointer-events:none;
}
.hero-eye {
    font-family:'JetBrains Mono',monospace;
    font-size:0.68rem;letter-spacing:3px;
    text-transform:uppercase;color:rgba(255,255,255,0.6);
    margin-bottom:0.55rem;
}
.hero-h1 {
    font-size:2.5rem;font-weight:800;color:#fff;
    letter-spacing:-1px;margin:0 0 0.5rem;line-height:1.15;
}
.hero-h1 span { color:#93c5fd; }
.hero-p {
    font-size:0.93rem;color:rgba(255,255,255,0.75);
    line-height:1.65;max-width:540px;margin-bottom:1.3rem;
}
.hero-chips { display:flex;gap:0.45rem;flex-wrap:wrap; }
.chip {
    font-family:'JetBrains Mono',monospace;font-size:0.67rem;
    font-weight:500;letter-spacing:0.4px;
    padding:0.27rem 0.72rem;border-radius:100px;
    background:rgba(255,255,255,0.17);color:rgba(255,255,255,0.9);
    border:1px solid rgba(255,255,255,0.25);
}

/* ── Pipeline bar ── */
.pipe-bar {
    display:flex;align-items:center;gap:0.4rem;
    background:var(--bg-card);border:1px solid var(--border);
    border-radius:var(--r-lg);padding:1.1rem 1.6rem;
    margin-bottom:1.6rem;box-shadow:var(--sh-sm);
    overflow-x:auto;
}
.pipe-step { display:flex;flex-direction:column;align-items:center;gap:0.3rem;min-width:90px; }
.pipe-icon {
    width:46px;height:46px;border-radius:var(--r-sm);
    display:flex;align-items:center;justify-content:center;
    font-size:1.22rem;box-shadow:var(--sh-sm);
}
.pi-blue   {background:var(--blue-lt);  border:1.5px solid var(--blue-bd);}
.pi-green  {background:var(--green-lt); border:1.5px solid var(--green-bd);}
.pi-orange {background:var(--orange-lt);border:1.5px solid var(--orange-bd);}
.pi-purple {background:var(--purple-lt);border:1.5px solid var(--purple-bd);}
.pi-teal   {background:var(--teal-lt);  border:1.5px solid var(--teal-bd);}
.pipe-lbl {
    font-family:'JetBrains Mono',monospace;font-size:0.59rem;
    color:var(--text-soft);text-align:center;letter-spacing:0.3px;line-height:1.4;
}
.pipe-arrow { color:var(--text-muted);font-size:1.1rem;flex-shrink:0; }

/* ── Section label ── */
.slabel {
    font-family:'JetBrains Mono',monospace;font-size:0.63rem;
    letter-spacing:2.5px;text-transform:uppercase;color:var(--text-muted);
    margin-bottom:0.65rem;display:flex;align-items:center;gap:0.55rem;
}
.slabel::after { content:'';flex:1;height:1px;background:var(--border); }

/* ── Metric tiles ── */
.m-row { display:grid;grid-template-columns:1fr 1fr;gap:0.65rem;margin-bottom:0.9rem; }
.m-tile { border-radius:var(--r-md);padding:1rem 1.1rem;box-shadow:var(--sh-sm); }
.mt-blue   {background:var(--blue-lt);  border:1px solid var(--blue-bd);}
.mt-green  {background:var(--green-lt); border:1px solid var(--green-bd);}
.mt-orange {background:var(--orange-lt);border:1px solid var(--orange-bd);}
.mt-purple {background:var(--purple-lt);border:1px solid var(--purple-bd);}
.mv { font-size:1.5rem;font-weight:800;line-height:1;margin-bottom:0.2rem; }
.mv-blue   { color:var(--blue);   }
.mv-green  { color:var(--green);  }
.mv-orange { color:var(--orange); }
.mv-purple { color:var(--purple); }
.ml {
    font-family:'JetBrains Mono',monospace;font-size:0.58rem;
    letter-spacing:1px;text-transform:uppercase;color:var(--text-soft);
}

/* ── Decision pills ── */
.dpill {
    display:inline-flex;align-items:center;gap:0.25rem;
    font-family:'JetBrains Mono',monospace;font-size:0.7rem;
    font-weight:600;letter-spacing:0.7px;text-transform:uppercase;
    padding:0.36rem 0.88rem;border-radius:100px;
}
.dp-ok   {background:var(--green-lt); color:var(--green); border:1.5px solid var(--green-bd);}
.dp-no   {background:var(--red-lt);   color:var(--red);   border:1.5px solid var(--red-bd);}
.dp-part {background:var(--orange-lt);color:var(--orange);border:1.5px solid var(--orange-bd);}
.dp-esc  {background:var(--purple-lt);color:var(--purple);border:1.5px solid var(--purple-bd);}
.dp-pend {background:var(--blue-lt);  color:var(--blue);  border:1.5px solid var(--blue-bd);}

/* ── Colored content boxes ── */
.cite-card {
    background:var(--blue-lt);border:1px solid var(--blue-bd);
    border-left:3px solid var(--blue);border-radius:var(--r-sm);
    padding:0.58rem 0.88rem;margin-bottom:0.42rem;
    font-family:'JetBrains Mono',monospace;font-size:0.71rem;
    color:#1e40af;line-height:1.55;
}
.rationale-box {
    background:var(--teal-lt);border:1px solid var(--teal-bd);
    border-left:3px solid var(--teal);border-radius:var(--r-sm);
    padding:0.95rem 1.05rem;font-size:0.87rem;color:#164e63;line-height:1.7;
}
.resp-box {
    background:#f0fdf9;border:1.5px solid var(--green-bd);
    border-top:4px solid var(--green);border-radius:var(--r-md);
    padding:1.35rem 1.45rem;font-size:0.9rem;line-height:1.8;
    color:var(--text-mid);white-space:pre-wrap;box-shadow:var(--sh-sm);
}
.next-box {
    background:var(--purple-lt);border:1px solid var(--purple-bd);
    border-left:3px solid var(--purple);border-radius:var(--r-sm);
    padding:0.82rem 1rem;font-size:0.87rem;color:#4c1d95;line-height:1.6;
}
.clarify-q {
    background:var(--blue-lt);border:1px solid var(--blue-bd);
    border-left:3px solid var(--blue);border-radius:var(--r-sm);
    padding:0.62rem 0.95rem;margin-bottom:0.42rem;
    font-size:0.87rem;color:var(--text-mid);
}
.comp-ok {
    background:var(--green-lt);border:1px solid var(--green-bd);
    border-radius:var(--r-sm);padding:0.72rem 1rem;
    color:#065f46;font-size:0.83rem;line-height:1.5;
}
.comp-flag {
    background:var(--orange-lt);border:1px solid var(--orange-bd);
    border-radius:var(--r-sm);padding:0.72rem 1rem;
    color:#9a3412;font-size:0.83rem;line-height:1.5;
}

/* ── Status banners ── */
.banner {
    border-radius:var(--r-sm);padding:0.82rem 1.05rem;
    margin-bottom:0.9rem;font-size:0.85rem;font-weight:500;line-height:1.5;
}
.b-info    {background:var(--blue-lt);  border:1px solid var(--blue-bd);  color:#1d4ed8;}
.b-ok      {background:var(--green-lt); border:1px solid var(--green-bd); color:#065f46;}
.b-warn    {background:var(--orange-lt);border:1px solid var(--orange-bd);color:#9a3412;}
.b-err     {background:var(--red-lt);   border:1px solid var(--red-bd);   color:#991b1b;}

/* ── Placeholder ── */
.placeholder {
    background:var(--bg-card);border:2px dashed var(--border-str);
    border-radius:var(--r-lg);padding:3.5rem 2rem;
    text-align:center;box-shadow:var(--sh-sm);
}

/* ── JSON viewer ── */
.jbox {
    background:#1e1e2e;border-radius:var(--r-sm);
    padding:1rem 1.2rem;font-family:'JetBrains Mono',monospace;
    font-size:0.71rem;color:#a6e3a1;overflow-x:auto;
    max-height:270px;overflow-y:auto;line-height:1.6;
}

/* ── Divider ── */
.hdiv {
    height:1px;
    background:linear-gradient(90deg,transparent,var(--border-str),transparent);
    margin:1.3rem 0;
}

/* ── Footer ── */
.foot {
    text-align:center;padding:2rem 0 0.5rem;
    font-family:'JetBrains Mono',monospace;
    font-size:0.63rem;color:var(--text-muted);letter-spacing:1.5px;
}

/* ── Streamlit widget overrides ── */
.stTextArea textarea {
    background:var(--bg-card) !important;
    border:1.5px solid var(--border-str) !important;
    border-radius:var(--r-md) !important;
    color:var(--text-dark) !important;
    font-family:'Plus Jakarta Sans',sans-serif !important;
    font-size:0.9rem !important;
    padding:0.88rem 1rem !important;
    box-shadow:var(--sh-sm) !important;
}
.stTextArea textarea:focus {
    border-color:var(--blue) !important;
    box-shadow:0 0 0 3px rgba(37,99,235,0.12) !important;
}
.stTextArea label,.stTextInput label,.stSelectbox label {
    font-weight:600 !important;font-size:0.81rem !important;color:var(--text-mid) !important;
}
.stSelectbox > div > div {
    background:var(--bg-card) !important;
    border:1.5px solid var(--border-str) !important;
    border-radius:var(--r-sm) !important;
    color:var(--text-dark) !important;
    box-shadow:var(--sh-sm) !important;
}
.stTextInput input {
    background:var(--bg-card) !important;
    border:1.5px solid var(--border-str) !important;
    border-radius:var(--r-sm) !important;
    color:var(--text-dark) !important;
    box-shadow:var(--sh-sm) !important;
}
.stTextInput input:focus,.stSelectbox > div > div:focus-within {
    border-color:var(--blue) !important;
    box-shadow:0 0 0 3px rgba(37,99,235,0.11) !important;
}
div[data-testid="stButton"] button {
    background:linear-gradient(135deg,#2563eb 0%,#1d4ed8 100%) !important;
    color:#fff !important;border:none !important;
    border-radius:var(--r-md) !important;
    font-family:'Plus Jakarta Sans',sans-serif !important;
    font-weight:700 !important;font-size:0.94rem !important;
    padding:0.75rem 1.5rem !important;width:100% !important;
    box-shadow:0 4px 14px rgba(37,99,235,0.32) !important;
    transition:all 0.18s ease !important;
}
div[data-testid="stButton"] button:hover {
    transform:translateY(-2px) !important;
    box-shadow:0 8px 24px rgba(37,99,235,0.42) !important;
}
[data-testid="stSidebar"] {
    background:var(--bg-sidebar) !important;
    border-right:1px solid var(--border) !important;
}
.streamlit-expanderHeader {
    background:var(--bg-input) !important;
    border:1px solid var(--border) !important;
    border-radius:var(--r-sm) !important;
    font-weight:600 !important;font-size:0.84rem !important;
    color:var(--text-mid) !important;
}
.stProgress > div > div > div {
    background:linear-gradient(90deg,var(--blue),var(--teal)) !important;
    border-radius:100px !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_pipeline():
    return SupportPipeline()


def decision_pill(dec: str) -> str:
    m = {
        "approve"            : ("dp-ok",   "✓ Approved"),
        "deny"               : ("dp-no",   "✗ Denied"),
        "partial"            : ("dp-part", "◑ Partial"),
        "needs_escalation"   : ("dp-esc",  "↑ Escalate"),
        "needs_clarification": ("dp-pend", "? Clarify"),
        "pending"            : ("dp-pend", "⏳ Pending"),
        "error"              : ("dp-no",   "✗ Error"),
    }
    cls, lbl = m.get(dec.lower(), ("dp-pend", dec.upper()))
    return f'<span class="dpill {cls}">{lbl}</span>'


# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:1.1rem 0 0.7rem;">
        <div style="font-size:1.3rem;font-weight:800;color:#111827;
                    letter-spacing:-0.4px;margin-bottom:0.12rem;">
            🛒 ShopEase
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;
                    color:#059669;letter-spacing:2px;text-transform:uppercase;">
            Support Agent v1.0
        </div>
    </div>
    <hr style="border:none;border-top:1px solid #e5e7eb;margin:0.4rem 0 0.9rem;">
    """, unsafe_allow_html=True)

    st.markdown('<div class="slabel">Pipeline Agents</div>', unsafe_allow_html=True)
    agents_sidebar = [
        ("🔍", "Triage Agent",     "#2563eb", "#eff6ff", "#bfdbfe"),
        ("📚", "Policy Retriever", "#059669", "#ecfdf5", "#a7f3d0"),
        ("✍️", "Writer Agent",     "#ea580c", "#fff7ed", "#fed7aa"),
        ("🛡️", "Compliance Agent", "#7c3aed", "#f5f3ff", "#ddd6fe"),
    ]
    for icon, name, color, bg, bd in agents_sidebar:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:0.55rem;
                    padding:0.5rem 0.72rem;margin-bottom:0.35rem;
                    background:{bg};border:1px solid {bd};border-radius:8px;">
            <span style="font-size:0.95rem;">{icon}</span>
            <span style="font-size:0.81rem;font-weight:600;color:#374151;flex:1;">{name}</span>
            <span style="width:7px;height:7px;border-radius:50%;
                         background:{color};box-shadow:0 0 5px {color}99;"></span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<hr style="border:none;border-top:1px solid #e5e7eb;margin:0.9rem 0;">', unsafe_allow_html=True)
    st.markdown('<div class="slabel">Sample Tickets</div>', unsafe_allow_html=True)

    templates = {
        "— Select a template —"   : "",
        "🔴 Damaged Item"          : "I received my order but the product arrived completely damaged. The box was crushed and the item inside is broken. I want a full refund immediately.",
        "🍎 Spoiled Perishable"    : "I ordered fresh strawberries and they arrived completely rotten. The packaging was also leaking. I want a refund for this order.",
        "❌ Cancel Order"           : "I placed an order 30 minutes ago and I want to cancel it immediately. I changed my mind.",
        "📦 Wrong Item Received"    : "I ordered a blue shirt size L but received a red shirt size M. Please send the correct item.",
        "🏷️ Final Sale Damaged"    : "I bought a clearance jacket marked as final sale but it arrived with a large tear in the fabric. I want a full refund.",
        "🌍 Region Restriction"    : "I am in Jammu and want express delivery for my order but the app is not showing this option.",
        "💳 Duplicate Charge"      : "I was charged twice for the same order. My bank shows two deductions of the exact same amount.",
        "🎟️ Coupon Not Working"    : "My coupon code SAVE20 is not working at checkout. It keeps saying invalid coupon.",
    }
    selected = st.selectbox("template", list(templates.keys()), label_visibility="collapsed")

    st.markdown('<hr style="border:none;border-top:1px solid #e5e7eb;margin:0.9rem 0;">', unsafe_allow_html=True)
    st.markdown('<div class="slabel">System Info</div>', unsafe_allow_html=True)
    for k, v in [
        ("Model", "llama-3.3-70b"), ("Embeddings", "MiniLM-L6-v2"),
        ("Vector DB", "FAISS"), ("Chunks", "76"), ("Documents", "12"),
    ]:
        st.markdown(f"""
        <div style="display:flex;justify-content:space-between;align-items:center;
                    padding:0.32rem 0;border-bottom:1px solid #f3f4f6;">
            <span style="font-family:'JetBrains Mono',monospace;font-size:0.63rem;
                         color:#9ca3af;text-transform:uppercase;letter-spacing:0.5px;">{k}</span>
            <span style="font-family:'JetBrains Mono',monospace;font-size:0.67rem;
                         color:#374151;font-weight:500;">{v}</span>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Hero
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eye">⚡ Multi-Agent · RAG · Policy-Grounded · Citation-Backed</div>
    <div class="hero-h1">ShopEase <span>Support</span><br>Resolution Agent</div>
    <div class="hero-p">
        Resolves customer support tickets using AI agents grounded strictly in
        policy documents. Every decision is backed by verifiable citations —
        zero hallucination tolerance.
    </div>
    <div class="hero-chips">
        <span class="chip">LangChain</span>
        <span class="chip">Groq LLM</span>
        <span class="chip">FAISS Vector DB</span>
        <span class="chip">4 AI Agents</span>
        <span class="chip">RAG Pipeline</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Pipeline flow
st.markdown("""
<div class="pipe-bar">
    <div class="pipe-step"><div class="pipe-icon pi-blue">🔍</div><div class="pipe-lbl">TRIAGE<br>AGENT</div></div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step"><div class="pipe-icon pi-green">📚</div><div class="pipe-lbl">POLICY<br>RETRIEVER</div></div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step"><div class="pipe-icon pi-orange">✍️</div><div class="pipe-lbl">RESOLUTION<br>WRITER</div></div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step"><div class="pipe-icon pi-purple">🛡️</div><div class="pipe-lbl">COMPLIANCE<br>AGENT</div></div>
    <div class="pipe-arrow">→</div>
    <div class="pipe-step"><div class="pipe-icon pi-teal">📋</div><div class="pipe-lbl">FINAL<br>OUTPUT</div></div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Two-Column Layout
# ─────────────────────────────────────────────
left, right = st.columns([1, 1.15], gap="large")

# ── LEFT: INPUT ──────────────────────────────
with left:
    st.markdown('<div class="slabel">01 · Customer Ticket</div>', unsafe_allow_html=True)

    ticket_text = st.text_area(
        "Customer complaint",
        value=templates.get(selected, ""),
        placeholder="Describe the customer's issue here...\n\nExample: I received a damaged item and want a full refund.",
        height=155,
    )

    st.markdown('<div class="slabel" style="margin-top:1.1rem;">02 · Order Context</div>', unsafe_allow_html=True)

    a1, a2 = st.columns(2)
    with a1: order_date    = st.text_input("Order Date",    value="2026-03-20", placeholder="YYYY-MM-DD")
    with a2: delivery_date = st.text_input("Delivery Date", value="2026-03-27", placeholder="Blank if not delivered")

    b1, b2 = st.columns(2)
    with b1:
        item_category = st.selectbox("Item Category", [
            "electronics","apparel","perishable","hygiene",
            "books","home_appliance","health_supplement",
            "subscription","cosmetics","other",
        ])
    with b2:
        fulfillment_type = st.selectbox("Fulfillment Type", ["first-party","marketplace"])

    c1, c2 = st.columns(2)
    with c1:
        shipping_region = st.selectbox("Shipping Region", [
            "Maharashtra","Delhi","Karnataka","Tamil Nadu",
            "Telangana","Gujarat","West Bengal","Kerala",
            "Jammu and Kashmir","Rajasthan","Punjab","Other",
        ])
    with c2:
        order_status = st.selectbox("Order Status", [
            "delivered","shipped","placed","returned","active",
        ])

    payment_method = st.selectbox("Payment Method", [
        "credit_card","debit_card","upi","net_banking","wallet","cod","emi",
    ])

    st.markdown("<div style='margin-top:1.1rem;'></div>", unsafe_allow_html=True)
    run_btn = st.button("⚡  Resolve Ticket", use_container_width=True)


# ── RIGHT: OUTPUT ─────────────────────────────
with right:
    st.markdown('<div class="slabel">03 · Resolution Output</div>', unsafe_allow_html=True)

    if not run_btn:
        st.markdown("""
        <div class="placeholder">
            <div style="font-size:3rem;margin-bottom:0.8rem;">🤖</div>
            <div style="font-size:1.12rem;font-weight:800;color:#111827;
                        margin-bottom:0.45rem;letter-spacing:-0.3px;">
                Ready to Resolve
            </div>
            <div style="font-size:0.87rem;color:#9ca3af;line-height:1.65;
                        max-width:290px;margin:0 auto;">
                Fill in the ticket and order details on the left, then click
                <strong style="color:#2563eb;">Resolve Ticket</strong>
                to run the 4-agent pipeline.
            </div>
            <div style="margin-top:1.4rem;display:flex;justify-content:center;
                        gap:0.45rem;flex-wrap:wrap;">
                <span style="background:#eff6ff;border:1px solid #bfdbfe;color:#1d4ed8;
                             border-radius:100px;padding:0.24rem 0.7rem;
                             font-size:0.68rem;font-family:'JetBrains Mono',monospace;">
                    Citation-backed
                </span>
                <span style="background:#ecfdf5;border:1px solid #a7f3d0;color:#065f46;
                             border-radius:100px;padding:0.24rem 0.7rem;
                             font-size:0.68rem;font-family:'JetBrains Mono',monospace;">
                    Zero hallucination
                </span>
                <span style="background:#f5f3ff;border:1px solid #ddd6fe;color:#4c1d95;
                             border-radius:100px;padding:0.24rem 0.7rem;
                             font-size:0.68rem;font-family:'JetBrains Mono',monospace;">
                    Compliance-checked
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if run_btn:
        if not ticket_text.strip():
            st.markdown('<div class="banner b-warn">⚠️ Please enter a customer ticket description before running.</div>', unsafe_allow_html=True)
        else:
            order_ctx = {
                "order_date"      : order_date or None,
                "delivery_date"   : delivery_date or None,
                "item_category"   : item_category,
                "fulfillment_type": fulfillment_type,
                "shipping_region" : shipping_region,
                "order_status"    : order_status,
                "payment_method"  : payment_method,
            }

            prog_ph   = st.empty()
            status_ph = st.empty()

            with prog_ph.container():
                st.markdown('<div class="banner b-info">🔄 Running 4-agent pipeline — please wait 15–30 seconds...</div>', unsafe_allow_html=True)
                prog_bar = st.progress(0)

            pipeline     = load_pipeline()
            res_store    = {}
            err_store    = {}

            def run_bg():
                try:
                    res_store["r"] = pipeline.run(ticket=ticket_text, order_context=order_ctx)
                except Exception as e:
                    err_store["e"] = str(e)

            steps = [
                (20, "🔍 Triage Agent — classifying ticket..."),
                (45, "📚 Policy Retriever — searching knowledge base..."),
                (70, "✍️  Writer Agent — drafting resolution..."),
                (88, "🛡️  Compliance Agent — reviewing for safety..."),
            ]
            t = threading.Thread(target=run_bg)
            t.start()
            si = 0
            while t.is_alive():
                if si < len(steps):
                    prog_bar.progress(steps[si][0])
                    status_ph.markdown(
                        f'<div style="font-family:\'JetBrains Mono\',monospace;'
                        f'font-size:0.73rem;color:#6b7280;margin-top:0.3rem;">'
                        f'{steps[si][1]}</div>',
                        unsafe_allow_html=True,
                    )
                    si += 1
                time.sleep(4)
            t.join()
            prog_bar.progress(100)
            prog_ph.empty()
            status_ph.empty()

            if "e" in err_store:
                st.markdown(f'<div class="banner b-err">❌ <strong>Error:</strong> {err_store["e"]}</div>', unsafe_allow_html=True)
            else:
                res    = res_store["r"]
                status = res.get("status", "resolved")
                dec    = res.get("decision", "pending")
                issue  = res.get("issue_type", "—").upper()
                conf   = res.get("confidence", "—").upper()
                cites  = res.get("citations", [])

                # Status banner
                if status == "needs_clarification":
                    st.markdown('<div class="banner b-info">❓ More information needed from the customer before this can be resolved.</div>', unsafe_allow_html=True)
                elif res.get("compliance_approved"):
                    st.markdown('<div class="banner b-ok">✅ Resolution approved by Compliance Agent — ready to send to customer.</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="banner b-warn">⚠️ Resolution was auto-corrected by Compliance Agent before sending.</div>', unsafe_allow_html=True)

                # Metric tiles
                st.markdown(f"""
                <div class="m-row">
                    <div class="m-tile mt-blue">
                        <div class="mv mv-blue">{issue}</div>
                        <div class="ml">Issue Type</div>
                    </div>
                    <div class="m-tile mt-green">
                        <div class="mv mv-green">{len(cites)}</div>
                        <div class="ml">Citations</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Decision row
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:1rem;">'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:0.62rem;'
                    f'color:#9ca3af;text-transform:uppercase;letter-spacing:1px;">Decision</span>'
                    f'{decision_pill(dec)}'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:0.62rem;'
                    f'color:#9ca3af;text-transform:uppercase;letter-spacing:1px;margin-left:0.4rem;">Confidence</span>'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:0.7rem;'
                    f'color:#374151;font-weight:600;">{conf}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                # Clarifying questions
                if status == "needs_clarification":
                    st.markdown('<div class="slabel">❓ Clarifying Questions</div>', unsafe_allow_html=True)
                    for q in res.get("clarifying_questions", []):
                        st.markdown(f'<div class="clarify-q">→ {q}</div>', unsafe_allow_html=True)
                    st.markdown('<div class="hdiv"></div>', unsafe_allow_html=True)

                # Rationale
                if res.get("rationale"):
                    with st.expander("📎 Policy Rationale", expanded=True):
                        st.markdown(f'<div class="rationale-box">{res["rationale"]}</div>', unsafe_allow_html=True)

                # Citations
                if cites:
                    with st.expander(f"🔖 Citations — {len(cites)} source(s)", expanded=True):
                        for c in cites:
                            st.markdown(f'<div class="cite-card">📌 {c}</div>', unsafe_allow_html=True)

                # Customer response
                resp = res.get("customer_response", "")
                if resp and not resp.strip().startswith("{"):
                    st.markdown('<div class="slabel" style="margin-top:1rem;">💬 Customer Response Draft</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="resp-box">{resp}</div>', unsafe_allow_html=True)

                # Next steps
                if res.get("next_steps"):
                    st.markdown('<div class="slabel" style="margin-top:1rem;">🔜 Internal Next Steps</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="next-box">→ {res["next_steps"]}</div>', unsafe_allow_html=True)

                # Compliance notes
                if res.get("compliance_notes"):
                    st.markdown("<div style='margin-top:0.75rem;'></div>", unsafe_allow_html=True)
                    if res.get("compliance_approved"):
                        st.markdown(f'<div class="comp-ok">✅ {res["compliance_notes"]}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="comp-flag">⚠️ {res["compliance_notes"]}</div>', unsafe_allow_html=True)

                # Raw JSON
                with st.expander("🔧 Raw JSON Output"):
                    st.markdown(f'<div class="jbox">{json.dumps(res, indent=2)}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────
st.markdown('<div class="hdiv"></div>', unsafe_allow_html=True)
st.markdown("""
<div class="foot">
    SHOPEASE SUPPORT AGENT · LANGCHAIN + GROQ + FAISS · ASSESSMENT 2 · MARCH 2026
</div>
""", unsafe_allow_html=True)