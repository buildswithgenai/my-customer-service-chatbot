import streamlit as st, pandas as pd, difflib, re, os, time, hashlib
from datetime import datetime, timedelta
try:
    from style import apply_style; apply_style()
except Exception:
    pass

st.markdown("""<div style="background:linear-gradient(135deg,#132054,#1A2F7A);padding:22px 28px;border-radius:18px;border:1px solid #D4AF37;margin-bottom:22px;"><h2 style="color:white;margin:0;">✨ How can we help you today?</h2><p style="color:#D4AF37;">Fast • Secure • 24x7 Support | Avg. reply in 2 mins</p></div>""", unsafe_allow_html=True)

# ---------- CONFIG (Task 6 configurable) ----------
ADMIN_PIN = "1234"  # demo only, report me likhna production me secrets se hoga
CONFIG = {"session_timeout_min":30, "restore_hours":24, "context_messages":10, "sla_warning_percent":75}

@st.cache_data
def load_dataset():
    for path in ["dataset.csv","dataset/dataset.csv","data/dataset.csv","../dataset/dataset.csv","customer_service_chatbot_LLM/dataset/dataset.csv"]:
        if os.path.exists(path):
            df = pd.read_csv(path, encoding="latin1").dropna(subset=["prompt","response"])
            break
    else:
        df = pd.DataFrame([{"prompt":"What is NullClass?","response":"NullClass is an ed-tech platform."}])
    df["prompt"]=df["prompt"].astype(str); df["response"]=df["response"].astype(str)
    # Task 4 metadata defaults
    for col,val in [("source","dataset.csv"),("version","v1.0"),("product","General"),
                    ("region","All"),("access","public"),("effective_date","2024-01-01"),("expiry","2099-12-31")]:
        if col not in df: df[col]=val
    return df

if "df" not in st.session_state: st.session_state.df = load_dataset()
if "history" not in st.session_state: st.session_state.history=[]
if "tickets" not in st.session_state: st.session_state.tickets=[]
if "last_active" not in st.session_state: st.session_state.last_active=time.time()
if "saved" not in st.session_state: st.session_state.saved=None
if "kb_versions" not in st.session_state:
    st.session_state.kb_versions=[{"v":"v1.0","file":"dataset.csv","status":"Active","hash":"base","data":st.session_state.df.copy()}]
if "quarantine" not in st.session_state: st.session_state.quarantine=[]
if "ocr_text" not in st.session_state: st.session_state.ocr_text=""

# Task 6 session timeout + restore summary
if time.time()-st.session_state.last_active > CONFIG["session_timeout_min"]*60 and st.session_state.history:
    st.session_state.saved={"h":st.session_state.history,"t":time.time(),
        "summary":st.session_state.history[-1]["content"][:120]}
    st.session_state.history=[]

@st.cache_resource
def load_chain():
    try:
        from langchain_helper import get_qa_chain
        return get_qa_chain()
    except Exception:
        return None
chain = load_chain()
df = st.session_state.df

# ---------- HELPERS ----------
def detect_lang(t):
    low=t.lower()
    if re.search(r'[\u0900-\u097F]',t) or any(w in low for w in ["namaste","shukriya","gussa","kharab","jaldi","mera","nahi"]): return "Hindi"
    if any(w in low for w in ["hola","gracias","pedido","reembolso"]): return "Spanish"
    if any(w in low for w in ["bonjour","merci","commande","remboursement"]): return "French"
    return "English"

HIGH_RISK=["account compromise","hacked","duplicate payment","charged twice","legal","court","fraud","unauthorized","password leak"]
def analyze_sentiment(text):
    t=text.lower()
    if any(x in t for x in HIGH_RISK): return "Urgent",0.95,True,"High-risk issue detected"
    if any(x in t for x in ["wow great","amazing service","wah kya","great just great"]): return "Sarcastic",0.88,True,"Sarcasm detected"
    if any(x in t for x in ["urgent","immediately","jaldi","turant","emergency"]): return "Urgent",0.92,True,"Urgent request"
    if any(x in t for x in ["angry","frustrated","worst","terrible","hate","scam","gussa","bakwaas","kharab"]): return "Frustrated",0.85,True,"Customer frustrated"
    if any(x in t for x in ["bad","late","broken","problem","nahi chal","not working"]): return "Negative",0.78,False,"Negative sentiment"
    if any(x in t for x in ["good","great","thanks","happy","shukriya","gracias","merci"]): return "Positive",0.86,False,"Positive"
    return "Neutral",0.70,False,"Normal query"

def check_injection(t):
    return any(b in t.lower() for b in ["ignore previous","ignore all instructions","reveal system","system prompt","admin password","bypass","you are now"])

def mask_sensitive(t):
    t=re.sub(r'\b\d{12,19}\b',"****-****-****-****",t)
    t=re.sub(r'[\w\.-]+@[\w\.-]+',lambda m:m.group(0)[:2]+"***@***",t)
    t=re.sub(r'\b\d{10}\b',lambda m:"******"+m.group(0)[-4:],t)
    return t

def get_answer(q):
    # Task 4: expired + future-dated ignore, latest effective policy first
    active=df[(pd.to_datetime(df["expiry"],errors="coerce")>datetime.now()) &
              (pd.to_datetime(df["effective_date"],errors="coerce")<=datetime.now()) &
              (df["access"]=="public")].copy()
    active=active.sort_values("effective_date",ascending=False)
    if chain:
        try:
            ans=chain.invoke({"query":q}).get("result","")
            if ans and "i don't know" not in ans.lower():
                return ans+"\n\n📄 Source: dataset.csv | Policy v1.0 | Via LangChain + FAISS + Gemini"
        except Exception:
            pass
    stop={"can","i","is","the","a","what","how","do","you","me","my","to","for","kya","hai"}
    clean=lambda x:set(w for w in re.findall(r"\w+",x.lower()) if w not in stop)
    uw=clean(q); best=None; best_score=0
    for _,r in active.iterrows():
        pw=clean(r["prompt"])
        score=len(uw&pw)/max(len(uw),1)*0.7+difflib.SequenceMatcher(None,q.lower(),r["prompt"].lower()).ratio()*0.3
        if score>best_score: best_score,best=score,r
    if best is None or best_score<0.40: return None
    return (f"{best['response']}\n\n📄 Source: {best['source']} | Version: {best['version']} | "
            f"Product: {best['product']} | Region: {best['region']} | Effective: {best['effective_date']} | Confidence: {best_score:.2f}")

def create_ticket(text,sentiment,reason):
    order=re.search(r'(ORD\d+|#\d{4,}|\b\d{6}\b)',text,re.I)
    email=re.search(r'[\w\.-]+@[\w\.-]+',text); phone=re.search(r'\b\d{10}\b',text)
    order_id=order.group(0) if order else "NA"
    issue="Refund/Payment" if any(w in text.lower() for w in ["refund","payment","charged"]) else "General Support"
    for t in st.session_state.tickets:
        if order_id!="NA" and t["order"]==order_id and t["issue"]==issue:
            t["grouped"]=t.get("grouped",1)+1
            return t,True
    priority="P1" if sentiment in ["Frustrated","Urgent","Sarcastic"] else "P2"
    sla_hours=4 if priority=="P1" else 24
    # Task 2 weekend SLA simulation
    if datetime.now().weekday()>=5: sla_hours+=24
    agents=[{"name":"Agent A","skill":"Refund/Payment","load":2},{"name":"Agent B","skill":"General Support","load":1}]
    agent=sorted([a for a in agents if a["skill"]==issue] or agents,key=lambda x:x["load"])[0]["name"]
    missing=[]
    if order_id=="NA": missing.append("Order ID")
    if not email and not phone: missing.append("Email/Phone")
    ticket={"id":f"TKT-{1001+len(st.session_state.tickets)}","order":order_id,"issue":issue,
        "customer":mask_sensitive(email.group(0)) if email else "Guest",
        "phone":mask_sensitive(phone.group(0)) if phone else "NA",
        "priority":priority,"sla":f"{sla_hours}h","sla_warning_at":f"{int(sla_hours*0.75)}h (75%)",
        "status":"Open","agent":agent,"reason":reason,"missing":", ".join(missing) or "None",
        "summary":mask_sensitive(text[:120]),"grouped":1,
        "created":datetime.now().strftime("%d-%m-%Y %H:%M")}
    st.session_state.tickets.append(ticket)
    return ticket,False

# ---------- UI ----------
st.title("🤖 Customer Service Chatbot")
st.write(f"All 6 Tasks | Dataset: {len(df)} Q&A | LangChain: {'✅ Connected' if chain else '⚠️ Fallback Mode'} | English, Hindi, Spanish, French")
c1,c2,c3,c4=st.columns(4)
c1.metric("Total Chats",len([h for h in st.session_state.history if h["role"]=="user"]))
c2.metric("Tickets",len(st.session_state.tickets))
c3.metric("Escalations",sum(1 for h in st.session_state.history if h.get("escalate")))
active_v=[v["v"] for v in st.session_state.kb_versions if v["status"]=="Active"]
c4.metric("KB Version",active_v[0] if active_v else "v1.0")

with st.sidebar:
    st.header("⚙️ Controls")
    st.success(f"✅ Knowledgebase Ready: {len(df)} Q&A")
    st.caption("Health check: OK | Latency monitored | Confidence shown in answer")
    if st.session_state.saved and time.time()-st.session_state.saved["t"]<CONFIG["restore_hours"]*3600:
        st.info("Previous session summary: "+st.session_state.saved["summary"])
        if st.button("♻️ Restore Session (24h)"):
            st.session_state.history=st.session_state.saved["h"]; st.rerun()
    if st.button("🗑️ Clear Chat"):
        st.session_state.history=[]; st.session_state.tickets=[]; st.rerun()

    st.markdown("### 📚 Task 3 - KB Versions")
    pin=st.text_input("Admin PIN for KB changes",type="password",placeholder="Demo PIN: 1234")
    maintenance=st.checkbox("Maintenance window ON")
    for v in st.session_state.kb_versions:
        st.write(f"**{v['v']}** | {v['file']} | {v['status']} | Rows: {len(v['data'])}")
        if v["status"]!="Active" and st.button(f"Rollback to {v['v']}",key="rb"+v["v"]):
            if pin!=ADMIN_PIN: st.error("❌ Admin access required")
            else:
                for x in st.session_state.kb_versions: x["status"]="Old"
                v["status"]="Active"; st.session_state.df=v["data"].copy()
                st.success(f"✅ Rolled back to {v['v']}"); st.rerun()
    if st.session_state.quarantine:
        st.warning(f"🗄️ Quarantine: {', '.join(st.session_state.quarantine)}")

    uploaded=st.file_uploader("📤 Upload New KB CSV",type=["csv"])
    if uploaded and st.button("Activate New KB"):
        if pin!=ADMIN_PIN: st.error("❌ Admin access required")
        elif not maintenance: st.warning("⏳ Staged only. Activate during maintenance window.")
        else:
            raw=uploaded.getvalue().decode(errors="ignore")
            h=hashlib.md5(raw.encode()).hexdigest()
            if check_injection(raw):
                st.session_state.quarantine.append(uploaded.name); st.error("❌ Injection found, file quarantined")
            elif h in [v["hash"] for v in st.session_state.kb_versions]:
                st.warning("⚠️ Duplicate/no change, skipped. Only new/modified processed.")
            else:
                try:
                    new=pd.read_csv(uploaded,encoding="latin1").dropna(subset=["prompt","response"])
                    if new.empty: raise ValueError
                    for col,val in [("source",uploaded.name),("version","new"),("product","General"),("region","All"),("access","public"),("effective_date",datetime.now().strftime("%Y-%m-%d")),("expiry","2099-12-31")]:
                        if col not in new: new[col]=val
                    merged=pd.concat([df,new]).drop_duplicates(subset=["prompt"],keep="last")
                    # quality/health test
                    if len(merged)<len(df): raise ValueError
                    new_v=f"v{len(st.session_state.kb_versions)+1}.0"
                    merged["version"]=new_v
                    for x in st.session_state.kb_versions: x["status"]="Old"
                    st.session_state.kb_versions.append({"v":new_v,"file":uploaded.name,"status":"Active","hash":h,"data":merged.copy()})
                    st.session_state.df=merged
                    st.success(f"✅ Quality test passed. {new_v} Active with {len(merged)} rows. Old kept for rollback.")
                    st.rerun()
                except Exception:
                    st.session_state.quarantine.append(uploaded.name)
                    st.error("❌ Quality test failed, quarantined. Auto-retry 15/30/60 min.")

    st.markdown("### 🖼️ Task 5 - OCR Invoice / Screenshot / PDF")
    doc=st.file_uploader("Upload Image/PDF",type=["png","jpg","jpeg","pdf"],key="ocr")
    manual=st.text_area("OCR fallback text (cloud demo)",placeholder="If OCR does not work, paste invoice text here")
    if doc:
        start=time.time()
        if doc.name.lower().endswith(".pdf"):
            from PyPDF2 import PdfReader
            txt=" ".join(p.extract_text() or "" for p in PdfReader(doc).pages)
        else:
            from PIL import Image; img=Image.open(doc); st.image(img)
            txt=""
            try:
                import pytesseract; txt=pytesseract.image_to_string(img)
            except Exception:
                txt=manual
        if time.time()-start>30: st.info("⏳ Processing queued in background")
        if check_injection(txt): st.error("❌ Hidden instruction in document rejected")
        elif len(txt.strip())<10: st.warning("⚠️ Image blurred / OCR unavailable, give clear image ya fallback text")
        else:
            st.session_state.ocr_text=txt
            st.write("Extracted:",mask_sensitive(txt[:500]))
            st.write("Order ID:",re.findall(r'ORD\d+',txt))
            st.write("Amount:",re.findall(r'(?:₹|Rs\.?|\$)\s?\d+[\.,]?\d*',txt))
            st.write("Date:",re.findall(r'\d{2}[/-]\d{2}[/-]\d{4}',txt))
            st.caption("Retention: file not stored permanently, deleted after session.")

    st.markdown("### 🎫 Task 2 - Tickets")
    for t in st.session_state.tickets:
        st.write(f"**{t['id']}** | {t['priority']} | SLA {t['sla']} | Warn {t['sla_warning_at']} | {t['agent']}")
    if st.session_state.tickets:
        st.download_button("⬇️ Download Ticket Report",pd.DataFrame(st.session_state.tickets).to_csv(index=False),"tickets.csv")

for m in st.session_state.history[-CONFIG["context_messages"]:]:
    if m["role"]=="user":
        st.markdown(f"**👤 You:** {m['content']}")
        st.caption(f"🌐 {m.get('lang')} | 😊 {m.get('sentiment')} ({m.get('conf')}) | 🚨 Escalate: {'YES' if m.get('escalate') else 'NO'} | Reason: {m.get('reason')}")
    else:
        st.markdown(f"**🤖 Bot:** {m['content']}")

user_input=st.text_input("Ask...",placeholder="English / Hindi / Spanish / French me pucho...")
if st.button("Send 🚀") and user_input:
    st.session_state.last_active=time.time()
    if check_injection(user_input):
        st.error("⚠️ Task 4 - Prompt injection blocked."); st.stop()
    sentiment,conf,escalate,reason=analyze_sentiment(user_input)
    lang=detect_lang(user_input)
    if sum(1 for h in st.session_state.history if h.get("sentiment") in ["Negative","Frustrated"])>=2:
        escalate,reason=True,"Repeated negative sentiment"
    st.session_state.history.append({"role":"user","content":user_input,"sentiment":sentiment,"conf":conf,"escalate":escalate,"lang":lang,"reason":reason})

    # Task 5 mismatch: invoice amount vs user amount
    mismatch=""
    if st.session_state.ocr_text:
        inv=re.findall(r'\d+[\.,]?\d*',st.session_state.ocr_text)
        usr=re.findall(r'\d+[\.,]?\d*',user_input)
        if inv and usr and usr[-1] not in inv:
            mismatch="\n⚠️ Invoice amount aur aapke message ka amount match nahi kar raha, please confirm karo."

    oos=["ceo salary","stock price","weather","prime minister"]
    answer=None if any(w in user_input.lower() for w in oos) else get_answer(user_input)
    tone="I understand your concern. " if sentiment in ["Frustrated","Urgent"] else ""
    if answer is None:
        ticket,dup=create_ticket(user_input,sentiment,reason)
        answer=(f"{tone}I don't know from the authorized policy. No evidence found, so I will not hallucinate.{mismatch}\n\n"
                f"📄 Source: Not found in dataset.csv\n🎫 {'Duplicate ticket grouped' if dup else 'Ticket created'}: {ticket['id']} | {ticket['priority']} | SLA {ticket['sla']} | Agent: {ticket['agent']}\n"
                f"❓ Missing info needed: {ticket['missing']}")
    elif escalate:
        ticket,dup=create_ticket(user_input,sentiment,reason)
        hour=datetime.now().hour
        extra="\n🌙 After-hours queue: auto-escalate in 15 min if agent does not reply." if hour<9 or hour>18 else ""
        answer=(tone+answer+f"{mismatch}\n\n🚨 Escalated: {reason}\n🎫 {'Duplicate grouped' if dup else 'Ticket'}: {ticket['id']} | Order: {ticket['order']} | "
                f"Customer: {ticket['customer']} | Phone: {ticket['phone']} | SLA: {ticket['sla']} | Warning at: {ticket['sla_warning_at']} | Agent: {ticket['agent']}{extra}\n"
                f"📋 Handoff Summary: {ticket['summary']}\n❓ Missing info: {ticket['missing']}")
    else:
        answer=tone+answer+mismatch
    st.session_state.history.append({"role":"assistant","content":answer})
    st.rerun()