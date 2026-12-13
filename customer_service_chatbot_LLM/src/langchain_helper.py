from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from langchain_core.documents import Document
import pandas as pd
import os

from dotenv import load_dotenv
load_dotenv()

# 1. MODEL FIX - gemini-3.5-flash exist nahi karta, ye wala sahi hai
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=os.environ.get("GOOGLE_API_KEY"),
    temperature=0.1
)

# 2. EMBEDDING FIX - instructor-large ki jagah halka + fast wala
# Streamlit Cloud pe bhi chalega
instructor_embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectordb_file_path = "faiss_index"

def find_dataset_path():
    # Jahan bhi dataset.csv ho, khud dhoond lega
    for p in ["dataset.csv", "dataset/dataset.csv", "../dataset/dataset.csv", "data/dataset.csv"]:
        if os.path.exists(p):
            return p
    return "dataset.csv"

def create_vector_db():
    path = find_dataset_path()
    print(f"Loading dataset from: {path}")

    # 3. CSVLoader ki jagah pandas - taaki prompt + response DONO aaye
    # CSVLoader sirf prompt leta tha, isliye jawab nahi milta tha
    df = pd.read_csv(path, encoding="latin1")
    df = df.dropna(subset=["prompt", "response"])

    docs = []
    for _, row in df.iterrows():
        # page_content me dono rakho - LLM ko context me response chahiye
        text = f"Question: {row['prompt']}\nAnswer: {row['response']}"
        docs.append(Document(page_content=text, metadata={"prompt": str(row['prompt'])}))

    print(f"Total docs: {len(docs)}")

    vectordb = FAISS.from_documents(documents=docs, embedding=instructor_embeddings)
    vectordb.save_local(vectordb_file_path)
    print("Vector DB created!")

def get_qa_chain():
    vectordb = FAISS.load_local(
        vectordb_file_path,
        instructor_embeddings,
        allow_dangerous_deserialization=True
    )

    # score_threshold hataya - warna har baar I don't know bolega
    retriever = vectordb.as_retriever(search_kwargs={"k": 3})

    prompt_template = """Given the following context and a question, generate an answer based on this context only.
    In the answer try to provide as much text as possible from "Answer" section in the source document context without making much changes.
    If the answer is not found in the context, kindly state "I don't know." Don't try to make up an answer.

    CONTEXT: {context}

    QUESTION: {question}"""

    PROMPT = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        input_key="query",
        return_source_documents=True,
        chain_type_kwargs={"prompt": PROMPT},
    )
    return chain

if __name__ == "__main__":
    create_vector_db()
    chain = get_qa_chain()
    # 4. OLD tarika chain("hello?") ab nahi chalta, invoke use karo
    result = chain.invoke({"query": "Do we have an EMI option?"})
    print(result["result"])