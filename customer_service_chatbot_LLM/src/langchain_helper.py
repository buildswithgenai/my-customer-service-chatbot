import os, pandas as pd
try:
    import streamlit as st
    if "GOOGLE_API_KEY" in st.secrets:
        os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]
except Exception:
    pass

vectordb_file_path = "faiss_index"

def find_dataset_path():
    for p in ["dataset.csv","dataset/dataset.csv","data/dataset.csv","../dataset/dataset.csv"]:
        if os.path.exists(p):
            return p
    return "dataset.csv"

def get_embeddings():
    from langchain_huggingface import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def create_vector_db(df=None):
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document
    if df is None:
        df = pd.read_csv(find_dataset_path(), encoding="latin1")
    df = df.dropna(subset=["prompt","response"])
    docs = [Document(page_content=f"Question: {r['prompt']}\nAnswer: {r['response']}",
            metadata={"prompt":str(r["prompt"]),"source":"dataset.csv"}) for _,r in df.iterrows()]
    db = FAISS.from_documents(docs, get_embeddings())
    db.save_local(vectordb_file_path)
    return True

def get_qa_chain():
    # API key nahi hai to crash nahi, None return hoga aur fallback chalega
    if not os.environ.get("GOOGLE_API_KEY"):
        return None
    try:
        from langchain_community.vectorstores import FAISS
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.prompts import PromptTemplate
        try:
            from langchain_classic.chains import RetrievalQA
        except Exception:
            from langchain.chains import RetrievalQA
        if not os.path.exists(vectordb_file_path):
            create_vector_db()
        db = FAISS.load_local(vectordb_file_path, get_embeddings(), allow_dangerous_deserialization=True)
        llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=os.environ["GOOGLE_API_KEY"], temperature=0.1)
        prompt = PromptTemplate(
            template="Answer only from context. If not found say I don't know.\nCONTEXT:{context}\nQUESTION:{question}",
            input_variables=["context","question"])
        return RetrievalQA.from_chain_type(llm=llm, chain_type="stuff",
            retriever=db.as_retriever(search_kwargs={"k":3}), input_key="query",
            return_source_documents=True, chain_type_kwargs={"prompt":prompt})
    except Exception as e:
        print("LangChain error:", e)
        return None