import streamlit as st

def apply_style():
    st.set_page_config(page_title="Customer Service Chatbot", page_icon="💬", layout="wide")
    st.markdown("""
    <style>
        .stApp {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        h1 {
            color: white !important;
            text-align: center;
            font-size: 48px !important;
            text-shadow: 2px 2px 10px rgba(0,0,0,0.3);
        }
        .stTextInput > div > div > input {
            background-color: white;
            border-radius: 25px !important;
            padding: 15px !important;
            border: none !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
        .stButton > button {
            background: linear-gradient(90deg, #FF6B6B, #FF8E53) !important;
            color: white !important;
            border: none !important;
            border-radius: 25px !important;
            padding: 10px 30px !important;
            font-weight: bold !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
        [data-testid="stSidebar"] {
            background: #1a1a2e !important;
        }
        [data-testid="stSidebar"] * {
            color: white !important;
        }
        .chat-message {
            padding: 15px;
            border-radius: 20px;
            margin: 10px 0;
            background: rgba(255,255,255,0.95);
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
    </style>
    """, unsafe_allow_html=True)