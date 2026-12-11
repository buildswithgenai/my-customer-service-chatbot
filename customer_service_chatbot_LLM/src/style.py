import streamlit as st

def apply_style():
    st.set_page_config(page_title="Luxe Support", page_icon="👑", layout="wide")
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;500;600&display=swap');

        .stApp {
            background: #0B1026 !important;
            font-family: 'Inter', sans-serif !important;
        }
        h1 {
            font-family: 'Playfair Display', serif !important;
            color: #FFFFFF !important;
            font-size: 44px !important;
        }
        p, label, span {
            color: #D8DEFF !important;
        }
        hr { border: 1px solid #D4AF37 !important; }

        /* Input Box - Royal Blue Card */
        .stTextInput > div > div > input {
            background: #16245A !important;
            color: white !important;
            border: 1px solid #2A3D8A !important;
            border-radius: 16px !important;
            padding: 16px 20px !important;
            font-size: 16px !important;
        }
        .stTextInput > div > div > input::placeholder {
            color: #9AA8E0 !important;
        }
        /* Send Button - Gold */
        .stButton > button {
            background: linear-gradient(135deg, #D4AF37, #B8962E) !important;
            color: #0B1026 !important;
            border: none !important;
            border-radius: 14px !important;
            padding: 12px 34px !important;
            font-weight: 700 !important;
            font-size: 15px !important;
            box-shadow: 0 8px 25px rgba(212,175,55,0.35) !important;
        }
        .stButton > button:hover {
            background: white !important;
            color: #0B1026 !important;
        }
        /* Sidebar - Deep Royal Blue */
        [data-testid="stSidebar"] {
            background: #0A1A4D !important;
            border-right: 1px solid #2A3D8A !important;
        }
        [data-testid="stSidebar"] * {
            color: white !important;
        }
        [data-testid="stSidebar"] .stButton > button {
            background: rgba(255,255,255,0.10) !important;
            color: white !important;
            border: 1px solid rgba(255,255,255,0.25) !important;
        }
        /* UPLOAD PDF FIX - isliye text nahi dikh raha tha */
        [data-testid="stFileUploader"] {
            background: #16245A !important;
            border: 1.5px dashed #D4AF37 !important;
            border-radius: 14px !important;
            padding: 12px !important;
        }
        [data-testid="stFileUploader"] *, [data-testid="stFileUploader"] small {
            color: white !important;
        }
        [data-testid="stFileUploader"] button {
            background: #D4AF37 !important;
            color: #0B1026 !important;
            border: none !important;
        }
        /* Chat message */
        [data-testid="stChatMessage"] {
            background: #132054 !important;
            border: 1px solid #2A3D8A !important;
            border-radius: 18px !important;
        }
    </style>
    """, unsafe_allow_html=True)