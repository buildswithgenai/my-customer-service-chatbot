# Customer Service Chatbot - LLM

AI customer support chatbot built during training and extended with 6 internship tasks.
Tech: Python, Streamlit, LangChain, FAISS, Gemini, HuggingFace Embeddings, Pandas

## Live Demo
Add your Streamlit live link here

## Dataset
76 Q&A in dataset.csv with prompt,response columns.
Google Drive dataset link: Add link here

## How to Run
pip install -r requirements.txt
streamlit run src/main.py

Add GOOGLE_API_KEY in .streamlit/secrets.toml
Without API key, app runs in safe dataset fallback mode.

Demo Admin PIN for KB upload: 1234

## Task 1 - Sentiment and Escalation
Positive, Negative, Neutral, Frustrated, Urgent, Sarcastic with confidence score.
Multilingual sentiment for Hindi, Spanish, French.
High-risk detection: hacked account, duplicate payment, legal threat.
Repeated negative sentiment auto-escalates. After-hours queue with 15 min auto-escalation.
Escalation reason and summary are recorded. Tone becomes empathetic for frustrated users.

## Task 2 - Ticket Workflow
Extracts Order ID, email, phone and issue type.
Priority P1/P2, SLA 4h/24h, weekend SLA extension, 75% SLA warning time.
Duplicate ticket detection and grouping of related issues.
Masked customer details for agent handoff, missing information request,
agent routing by skill and workload, downloadable ticket report.

## Task 3 - Knowledge Base Pipeline
KB versioning v1.0, v2.0 with active/old status and one-click rollback.
Only new/modified rows are merged using duplicate hash check.
Admin PIN access control, maintenance window activation,
quality test before activation, invalid/injected files go to quarantine,
retry message 15/30/60 min, health check and confidence monitoring.

## Task 4 - RAG Assistant
LangChain + FAISS + Gemini retrieval from authorized dataset only.
Every answer shows source, version, product, region, effective date and confidence.
Expired and future-dated policies are ignored, latest policy is preferred.
If no evidence is found, bot refuses and creates a human review ticket instead of hallucinating.
Prompt injection is blocked.

## Task 5 - Image, Invoice and PDF OCR
Upload screenshot, invoice image or PDF.
Extracts Order ID, amount and date. Blurred image asks for clear upload.
Unsafe files and hidden instructions in documents are rejected.
Invoice amount mismatch with user message is flagged.
Personal and payment details are masked. Files are not stored permanently.

## Task 6 - Multilingual Support
English plus 3 additional languages: Hindi, Spanish, French.
Mixed-language and transliteration support, Order IDs and names are preserved.
Last 10 messages context, session ends after 30 min inactivity,
previous session can be restored within 24 hours with summary.
Timeout, context and SLA settings are configurable in CONFIG.

## Extra Features
Analytics dashboard, ticket CSV download, agent handoff summary.

## Limitations
OCR uses Tesseract when available, with cloud fallback text input.
Admin PIN is for demo, production will use secure authentication.
