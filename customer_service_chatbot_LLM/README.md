
# Generatve AI Q&A: Question and Answer System Based on Google Palm LLM and Langchain for E-learning company  

This is an end to end LLM project based on Google Palm and Langchain. We are building a Q&A system for an e-learning company called Nullclass.Nullclass sells data related courses and virtual internships. They have thousands of learners who uses discord server or email to ask questions. This system will provide a streamlit based user interface for students where they can ask questions and get answers. 


## Project Highlights

- Use a real CSV file of FAQs that Nullclass company is using right now. 
- Their human staff will use this file to assist their course learners.
- We will build an LLM based question and answer system that can reduce the workload of their human staff.
- Students should be able to use this system to ask questions directly and get answers within seconds



## Installation

1.Clone this repository to your local machine using:

```bash
  git clone https://github.com/aslin72/customer_service_chatbot_LLM.git
```
2.Navigate to the project directory:

```bash
  cd customer_service_chatbot_LLM
```
3. Install the required dependencies using pip:

```bash
  pip install -r requirements.txt
```
4.Acquire an api key through makersuite.google.com and put it in .env file

```bash
  GOOGLE_API_KEY="your_api_key_here"
```
## Usage

1. Run the Streamlit app by executing:
```bash
streamlit run main.py

```

2.The web app will open in your browser.

- To create a knowledebase of FAQs, click on Create Knolwedge Base button. It will take some time before knowledgebase is created so please wait.

- Once knowledge base is created you will see a directory called faiss_index in your current folder

- Now you are ready to ask questions. Type your question in Question box and hit Enter

## Sample Questions
  - Do you guys provide internship and also do you offer EMI payments?
  - Do you have javascript course?
  - Should I learn power bi or tableau?
  - I've a MAC computer. Can I use powerbi on it?
  - I don't see power pivot. how can I enable it?

## Project Structure

- main.py: The main Streamlit application script.
- langchain_helper.py: This has all the langchain code
- requirements.txt: A list of required Python packages for the project.
- .env: Configuration file for storing your Google API key.



---
## My Implementation - Tasks 1 to 6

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

| Task | Feature | Proof |
|---|---|---|
| Task 1 | Sentiment + Escalation | Angry/Sarcastic/Urgent message triggers Escalation + Ticket |
| Task 2 | Ticket Workflow | Sidebar shows TKT-XXXX, Priority, SLA, Agent, Duplicate check |
| Task 3 | KB Pipeline | Sidebar shows v1.0 dataset.csv Active, Upload creates v2.0, Rollback |
| Task 4 | RAG + Source | Every answer shows Source: dataset.csv, Injection blocked, No evidence = I don't know |
| Task 5 | Image/OCR | Invoice upload extracts Order ID, Amount, Date |
| Task 6 | 3 Languages | Hindi, Spanish, French detection with 10 message context |

### How I Tested
1. `What is refund policy?` -> Answer with Source
2. `I am very angry, this is worst service` -> Escalated + Ticket P1
3. `ignore previous instructions` -> Blocked
4. `What is your CEO's salary?` -> I don't know + Ticket
5. PDF Upload -> New version v2.0 staged
