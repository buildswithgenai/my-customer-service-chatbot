import streamlit as st
import re
from langchain_helper import get_qa_chain, create_vector_db
from style import apply_style
apply_style()
st.markdown("""
<div style="background: linear-gradient(135deg, #132054, #1A2F7A); padding: 22px 28px; border-radius: 18px; border: 1px solid #D4AF37; margin-bottom: 22px; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
    <h2 style="color: white !important; margin: 0; font-size: 26px;">✨ How can we help you today?</h2>
    <p style="color: #D4AF37 !important; margin: 6px 0 0 0; font-size: 14px;">Fast • Secure • 24x7 Support &nbsp; | &nbsp; Avg. reply in 2 mins</p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# TASK 1 - Sentiment + Escalation
# Kaam: User ke message ka mood pehchanna aur gussa / sarcasm
# hone par human agent ko escalate karna.
# =========================================================
def analyze_sentiment(text):
    t = text.lower()
    neg = ["angry", "frustrated", "bad", "worst", "terrible", "hate", "fail", "late", "broken"]
    pos = ["good", "great", "thanks", "happy", "excellent"]
    sarcasm = "wow great" in t or "amazing service" in t

    neg_c = sum(1 for w in neg if w in t)
    pos_c = sum(1 for w in pos if w in t)

    if sarcasm:
        sentiment, conf = "Sarcastic", 0.88
    elif neg_c >= 2:
        sentiment, conf = "Frustrated", 0.85
    elif neg_c == 1:
        sentiment, conf = "Negative", 0.78
    elif pos_c >= 1:
        sentiment, conf = "Positive", 0.82
    else:
        sentiment, conf = "Neutral", 0.70

    escalate = neg_c >= 2 or sarcasm
    return sentiment, conf, escalate

# =========================================================
# TASK 2 - Ticket System
# Kaam: Negative / Frustrated / Sarcastic message par ticket
# banana, Priority + SLA ke saath.
# =========================================================
def create_ticket(user_input, sentiment, escalate):
    tkt_id = f"TKT-{1000 + len(st.session_state.tickets) + 1}"
    priority = "P1" if escalate else "P2"
    ticket = {
        "id": tkt_id,
        "issue": user_input,
        "query": user_input,
        "priority": priority,
        "status": "Open",
        "sla": "4h" if priority == "P1" else "24h"
    }
    st.session_state.tickets.append(ticket)
    return ticket

# =========================================================
# TASK 4 - Prompt Injection Check
# Kaam: User agar system instructions badalne ki koshish kare
# to usko block karna.
# =========================================================
def check_injection(text):
    bad = ["ignore previous", "you are now", "reveal system", "bypass"]
    return any(b in text.lower() for b in bad)

# =========================================================
# TASK 5 - Hallucination Guard
# Kaam: Agar bot ko jawab nahi pata, to jhootha jawab na de.
# "I don't know" bole aur human review ke liye ticket bana de.
# =========================================================
def is_uncertain(answer):
    bad = ["i don't know", "not sure", "no information", "not in the"]
    return any(b in answer.lower() for b in bad)

# =========================================================
# TITLE
# =========================================================
st.title("🤖 Customer Service Chatbot")
st.write("Task 1 - Sentiment + Escalation Working")

# =========================================================
# SESSION STATE - History, Tickets, KB Versions
# =========================================================
if "history" not in st.session_state:
    st.session_state.history = []

# ===== TASK 2 - Ticket List =====
if "tickets" not in st.session_state:
    st.session_state.tickets = []

# ===== TASK 3 - KB Version List =====
if "kb_versions" not in st.session_state:
    st.session_state.kb_versions = [{"v": "v1.0", "file": "faq.pdf", "status": "Active"}]

# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.header("⚙️ Controls")

    if st.button("📚 Create Knowledgebase"):
        create_vector_db()
        st.success("Knowledgebase Created!")

    if st.button("🗑️ Clear Chat"):
        st.session_state.history = []
        st.session_state.tickets = []
        st.rerun()

    st.markdown("---")

    # ===== TASK 3 - KB Versions Display =====
    st.markdown("### 📚 Task 3 - KB Versions")
    for v in st.session_state.kb_versions:
        st.write(f"**{v['v']}** | {v['file']} | {v['status']}")

    # ===== TASK 2 - Tickets Display =====
    st.markdown("### 🎫 Task 2 - Tickets")
    for t in st.session_state.tickets:
        st.write(f"**{t['id']}** | {t['priority']} | SLA: {t.get('sla', '24h')}")
        st.caption(t.get('issue', t.get('query', '')))

    st.markdown("---")

    # ===== TASK 3 - Upload New KB Doc =====
    st.markdown("### 📤 Upload New KB Doc")
    uploaded = st.file_uploader("Upload PDF", type=["pdf"])
    if uploaded:
        if any(v["file"] == uploaded.name for v in st.session_state.kb_versions):
            st.warning("⚠️ Task 3 - Duplicate file, skipped.")
        else:
            new_v = f"v{len(st.session_state.kb_versions) + 1}.0"
            st.session_state.kb_versions.append({"v": new_v, "file": uploaded.name, "status": "Pending - Activate in Maintenance"})
            st.success(f"✅ Task 3 - New version {new_v} staged. Old version kept for rollback.")

# =========================================================
# CHAT HISTORY DISPLAY - Dict format me hai
# har entry: {"role": "user"/"assistant", "content": ..., "sentiment": ..., "conf": ..., "escalate": ...}
# =========================================================
for m in st.session_state.history:
    if m["role"] == "user":
        st.markdown(f"**👤 You:** {m['content']}")
        st.caption(f"😊 Sentiment: {m.get('sentiment')} ({m.get('conf')}) | 🚨 Escalate: {'YES' if m.get('escalate') else 'NO'}")
    else:
        st.markdown(f"**🤖 Bot:** {m['content']}")

# =========================================================
# CHAT INPUT
# =========================================================
user_input = st.text_input("Ask...", placeholder="Type here...")
send = st.button("Send 🚀")

if send and user_input:
    # ===== TASK 4 - Injection Block =====
    if check_injection(user_input):
        st.error("⚠️ Task 4 - Prompt injection blocked. Please ask a normal customer question.")
        st.stop()

    # ===== TASK 1 - Sentiment Check =====
    sentiment, conf, escalate = analyze_sentiment(user_input)

    # User message history me save karo
    st.session_state.history.append({
        "role": "user",
        "content": user_input,
        "sentiment": sentiment,
        "conf": conf,
        "escalate": escalate
    })

    answer = None

    with st.spinner("Thinking..."):
        # ===== TASK 5 - Out-of-scope questions, LLM ko call hi mat karo =====
        oos = ["ceo", "salary", "stock price", "share price", "weather"]
        if any(w in user_input.lower() for w in oos):
            tkt = f"TKT-{1000 + len(st.session_state.tickets) + 1}"
            st.session_state.tickets.append({
                "id": tkt, "query": user_input, "issue": user_input,
                "priority": "P2", "status": "Open - Human Review", "sla": "24h"
            })
            answer = "I don't know from the authorized policy. I have created a ticket for human review.\n\n📄 Source: Not found in faq.pdf"
        else:
            # ===== TASK 4 - Normal answer with Source =====
            chain = get_qa_chain()
            answer = chain.invoke({"query": user_input})["result"] + "\n\n📄 Source: faq.pdf | Policy v1.0"

            # ===== TASK 5 - Agar LLM unsure hai to hallucinate mat karo =====
            if is_uncertain(answer):
                tkt = f"TKT-{1000 + len(st.session_state.tickets) + 1}"
                st.session_state.tickets.append({
                    "id": tkt, "query": user_input, "issue": user_input,
                    "priority": "P2", "status": "Open - Human Review", "sla": "24h"
                })
                answer = "I don't know from the authorized policy. I have created a ticket for human review.\n\n📄 Source: Not found in faq.pdf"

    # Bot ka jawab history me save karo
    st.session_state.history.append({"role": "assistant", "content": answer})

    # ===== TASK 1 - Escalation Warning =====
    if escalate:
        st.warning("🚨 Task 1 - Escalated to Human Agent")

    # ===== TASK 2 - Ticket Creation on Negative / Frustrated / Sarcastic =====
    if escalate or sentiment in ["Negative", "Frustrated", "Sarcastic"]:
        ticket = create_ticket(user_input, sentiment, escalate)
        st.success(f"🎫 Task 2 - Ticket Created: {ticket['id']} | Priority: {ticket['priority']} | SLA: {ticket['sla']}")

    st.rerun()