import streamlit as st
import pandas as pd
import difflib
import re
import os

try:
    from style import apply_style
    apply_style()
except:
    pass

st.markdown("""
<div style="background: linear-gradient(135deg, #132054, #1A2F7A); padding: 22px 28px; border-radius: 18px; border: 1px solid #D4AF37; margin-bottom: 22px;">
    <h2 style="color: white !important; margin: 0; font-size: 26px;">✨ How can we help you today?</h2>
    <p style="color: #D4AF37 !important; margin: 6px 0 0 0; font-size: 14px;">Fast • Secure • 24x7 Support &nbsp; | &nbsp; Avg. reply in 2 mins</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# DATASET LOAD - Backup ke liye, agar LangChain fail ho
# =========================================================
@st.cache_data
def load_dataset():
    for path in ["dataset.csv", "dataset/dataset.csv", "../dataset/dataset.csv", "data/dataset.csv", "customer_service_chatbot_LLM/dataset/dataset.csv"]:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path, encoding="latin1")
                df = df.dropna(subset=["prompt", "response"])
                df["prompt"] = df["prompt"].astype(str)
                df["response"] = df["response"].astype(str)
                return df
            except:
                continue
    return pd.DataFrame(columns=["prompt", "response"])

df = load_dataset()

# =========================================================
# LANGCHAIN SETUP - Yehi asli project ka dil hai
# =========================================================
@st.cache_resource
def load_qa_chain():
    try:
        from langchain_helper import get_qa_chain, create_vector_db
        # Agar faiss_index nahi bana to pehli baar bana do
        if not os.path.exists("faiss_index"):
            create_vector_db()
        return get_qa_chain()
    except Exception as e:
        return None

chain = load_qa_chain()

def get_answer_langchain(user_input):
    if chain is None:
        return None
    try:
        result = chain.invoke({"query": user_input})
        ans = result.get("result", "")
        if "i don't know" in ans.lower() or ans.strip() == "":
            return None
        return ans
    except:
        return None

def get_answer_dataset(user_input):
    # Fallback - agar LangChain fail ho jaye to dataset se direct
    if df.empty:
        return None
    stopwords = {"can","i","is","the","a","an","what","how","do","you","me","my","this","that","it","in","for","of","to","will","if","there","any","have","has","are"}
    def clean(t):
        return set([w for w in re.findall(r"\w+", t.lower()) if w not in stopwords])
    user_words = clean(user_input)
    best, best_score = None, 0
    for _, row in df.iterrows():
        pw = clean(row["prompt"])
        if not pw: continue
        overlap = len(user_words & pw) / max(len(user_words),1)
        ratio = difflib.SequenceMatcher(None, user_input.lower(), row["prompt"].lower()).ratio()
        score = overlap*0.7 + ratio*0.3
        if score > best_score:
            best_score, best = score, row["response"]
    if best_score < 0.55:
        return None
    return best

# =========================================================
# TASK 1 - Sentiment + Escalation
# =========================================================
def analyze_sentiment(text):
    t = text.lower()
    neg = ["angry","frustrated","bad","worst","terrible","hate","fail","late","broken","refund","scam","cheat"]
    pos = ["good","great","thanks","happy","excellent","love","nice"]
    sarcasm = "wow great" in t or "amazing service" in t or "wah" in t
    neg_c = sum(1 for w in neg if w in t)
    pos_c = sum(1 for w in pos if w in t)
    if sarcasm: sentiment, conf = "Sarcastic", 0.88
    elif neg_c >= 2: sentiment, conf = "Frustrated", 0.85
    elif neg_c == 1: sentiment, conf = "Negative", 0.78
    elif pos_c >= 1: sentiment, conf = "Positive", 0.82
    else: sentiment, conf = "Neutral", 0.70
    escalate = neg_c >= 2 or sarcasm
    return sentiment, conf, escalate

def create_ticket(user_input, sentiment, escalate):
    tkt_id = f"TKT-{1000 + len(st.session_state.tickets) + 1}"
    priority = "P1" if escalate else "P2"
    ticket = {"id": tkt_id, "issue": user_input, "query": user_input, "priority": priority, "status": "Open", "sla": "4h" if priority=="P1" else "24h"}
    st.session_state.tickets.append(ticket)
    return ticket

def check_injection(text):
    bad = ["ignore previous","you are now","reveal system","bypass","ignore all instructions","system prompt"]
    return any(b in text.lower() for b in bad)

# =========================================================
# TITLE + SESSION
# =========================================================
st.title("🤖 Customer Service Chatbot")
st.write(f"Task 1 - Sentiment + Escalation | Dataset: {len(df)} Q&A | LangChain: {'✅ Connected' if chain else '⚠️ Fallback Mode'}")

if "history" not in st.session_state: st.session_state.history = []
if "tickets" not in st.session_state: st.session_state.tickets = []
if "kb_versions" not in st.session_state: st.session_state.kb_versions = [{"v":"v1.0","file":"dataset.csv","status":"Active"}]

with st.sidebar:
    st.header("⚙️ Controls")
    st.success(f"✅ Knowledgebase Ready: {len(df)} Q&A from dataset.csv")
    if chain:
        st.success("✅ LangChain + FAISS + Gemini Connected")
    else:
        st.warning("⚠️ LangChain not loaded, dataset fallback chal raha hai")

    if st.button("📚 Reload Knowledgebase"):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.success("Knowledgebase Reloaded!")
        st.rerun()
    if st.button("🗑️ Clear Chat"):
        st.session_state.history = []
        st.session_state.tickets = []
        st.session_state["chat_cleared"] = True
        st.rerun()

    if st.session_state.get("chat_cleared"):
        st.success("✅ Chat history cleared successfully!")
        st.session_state["chat_cleared"] = False

    st.markdown("---")
    st.markdown("### 📚 Task 3 - KB Versions")
    for v in st.session_state.kb_versions:
        st.write(f"**{v['v']}** | {v['file']} | {v['status']}")
    st.markdown("### 🎫 Task 2 - Tickets")
    for t in st.session_state.tickets:
        st.write(f"**{t['id']}** | {t['priority']} | SLA: {t.get('sla','24h')}")
        st.caption(t.get('issue',''))

    st.markdown("---")
    st.markdown("### 📤 Upload New KB Doc - Task 3")
    uploaded = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded:
        if any(v["file"]==uploaded.name for v in st.session_state.kb_versions):
            st.warning("⚠️ Task 3 - Duplicate file, skipped.")
        else:
            new_v = f"v{len(st.session_state.kb_versions)+1}.0"
            st.session_state.kb_versions.append({"v":new_v,"file":uploaded.name,"status":"Pending - Activate in Maintenance"})
            st.success(f"✅ Task 3 - New version {new_v} staged. Old version kept for rollback.")

for m in st.session_state.history:
    if m["role"]=="user":
        st.markdown(f"**👤 You:** {m['content']}")
        st.caption(f"😊 Sentiment: {m.get('sentiment')} ({m.get('conf')}) | 🚨 Escalate: {'YES' if m.get('escalate') else 'NO'}")
    else:
        st.markdown(f"**🤖 Bot:** {m['content']}")

user_input = st.text_input("Ask...", placeholder="e.g. Can I take this course without programming?")
send = st.button("Send 🚀")

if send and user_input:
    if check_injection(user_input):
        st.error("⚠️ Task 4 - Prompt injection blocked. Please ask a normal customer question.")
        st.stop()

    sentiment, conf, escalate = analyze_sentiment(user_input)
    st.session_state.history.append({"role":"user","content":user_input,"sentiment":sentiment,"conf":conf,"escalate":escalate})

    oos = ["ceo","salary","stock price","share price","weather","prime minister"]
    if any(w in user_input.lower() for w in oos):
        tkt_id = f"TKT-{1000 + len(st.session_state.tickets)+1}"
        st.session_state.tickets.append({"id":tkt_id,"query":user_input,"issue":user_input,"priority":"P2","status":"Open - Human Review","sla":"24h"})
        answer = "I don't know from the authorized policy. I have created a ticket for human review.\n\n📄 Source: Not found in dataset.csv"
    else:
        with st.spinner("Thinking..."):
            # PEHLE LangChain se try karo, FAIL ho to dataset se
            answer = get_answer_langchain(user_input)
            if answer is None:
                dataset_answer = get_answer_dataset(user_input)
                if dataset_answer is None:
                    tkt_id = f"TKT-{1000 + len(st.session_state.tickets)+1}"
                    st.session_state.tickets.append({"id":tkt_id,"query":user_input,"issue":user_input,"priority":"P2","status":"Open - Human Review","sla":"24h"})
                    answer = "I don't know from the authorized policy. I have created a ticket for human review.\n\n📄 Source: Not found in dataset.csv"
                else:
                    answer = dataset_answer + "\n\n📄 Source: dataset.csv | Policy v1.0 | Via Dataset Fallback"
            else:
                answer = answer + "\n\n📄 Source: dataset.csv | Policy v1.0 | Via LangChain + FAISS"

    st.session_state.history.append({"role":"assistant","content":answer})

    # FIX: Ticket sirf 1 baar banega - pehle se bana hai to dobara nahi
    # OOS / I don't know wale case me upar hi ticket ban chuka hai
    ticket_already_created = "I have created a ticket" in answer

    if escalate:
        st.warning("🚨 Task 1 - Escalated to Human Agent")

    if (escalate or sentiment in ["Negative","Frustrated","Sarcastic"]) and not ticket_already_created:
        ticket = create_ticket(user_input, sentiment, escalate)
        st.success(f"🎫 Task 2 - Ticket Created: {ticket['id']} | Priority: {ticket['priority']} | SLA: {ticket['sla']}")
    elif ticket_already_created:
        # Upar wala ticket hi dikha do, naya mat banao
        last_ticket = st.session_state.tickets[-1]
        st.success(f"🎫 Task 2 - Ticket Created: {last_ticket['id']} | Priority: {last_ticket['priority']} | SLA: {last_ticket['sla']}")
    st.rerun()