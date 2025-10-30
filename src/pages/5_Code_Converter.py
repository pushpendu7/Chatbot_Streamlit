import os
import uuid
import ollama
import socket
import logging
import streamlit as st
import config.config as conf


os.environ['NO_PROXY'] = 'localhost,127.0.0.1,::1'

logger = logging.getLogger(__name__)

API_URL = conf.API_URL


# Set Page Config
st.set_page_config(
    page_title = "Code Converter",
    page_icon = "👩‍💻",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

CSS_FILE = conf.RAG_ASSISTANT_CSS

with open(CSS_FILE) as f:
    css = f.read()

st.markdown(
    f"""
<style>
    .st-emotion-cache-kgpedg:before {{
        content: "𖡎 GenAI Hub";
        font-weight: bold;
        font-size: xx-large;
    }}
</style>""",
        unsafe_allow_html=True,
    )

st.markdown(f'<style>{css}</style>', unsafe_allow_html = True)

cols4 = st.columns([1, 20])

with cols4[0]:
    if st.button(label = "🏠︎"):
        st.switch_page("Home.py")
with cols4[1]:
    st.title("👩‍💻 Code Converter", anchor = False)
st.subheader("Convert BTEQ code to Spark SQL", divider = "red", anchor = False)

st.file_uploader(
    "🗐 Upload a BTEQ script",
    type = ["btq", "bteq"],
    accept_multiple_files = False
)