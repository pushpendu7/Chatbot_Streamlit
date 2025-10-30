import os
import uuid
import ollama
import socket
import logging
import streamlit as st
import config.config as conf
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from lib.llm_methods import LLM_Methods

os.environ['NO_PROXY'] = 'localhost,127.0.0.1,::1'

logger = logging.getLogger(__name__)

API_URL = conf.API_URL

def available_models() -> list:
    ollama_client = ollama.Client()
    llm = ollama_client.list()
    model_list = [i['model'] for i in llm['models']]
    return model_list


AVAILABLE_MODELS: list[str] = available_models()  

# Get default index of models
for i, model in enumerate(AVAILABLE_MODELS):
    if "llama3.1" in model:
        default_model_index: int = i
        break
    else:
        default_model_index: int = None
    
for i, model in enumerate(AVAILABLE_MODELS):
    if "nomic" in model:
        default_embeding_model_index: int = i
        break
    else:
        default_embeding_model_index: int = None


# Set Page Config
st.set_page_config(
    page_title = "RAG Assistant",
    page_icon = "🤖",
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
# st.title("🤖 GenAI Assistant", anchor = False)

cols4 = st.columns([1, 10, 2])

with cols4[0]:
    if st.button(label = "🏠︎"):
        st.switch_page("Home.py")
with cols4[1]:
    st.title("🤖 RAG Assistant", anchor = False)
with cols4[2]:
    st.button("Clear Chat", on_click = lambda: st.session_state.messages.clear(), type = "primary")


if len(AVAILABLE_MODELS) == 0:
    st.info(f"""No models found...! Please download a model from Ollama library to proceed. 
               
Command:

    ollama pull <model name>
               
You can visit the website: https://ollama.com/library to get models names.

Alternatively, go to Settings page to download a model.""", icon = "⚠")

    if st.button("Settings"):
        st.switch_page("pages/0_Settings.py")
        
else:
    # Initialize chat session in streamlit
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())

    if "rag_sources" not in st.session_state:
        st.session_state.rag_sources = []

    if "messages" not in st.session_state:
        st.session_state.messages = [{
            "role": "assistant",
            "content": "Hi there! How can I help you today?"
        }]


    llm_models: dict[str] = {}
    for model in AVAILABLE_MODELS:
        model_name: str = model.split(":")[0]
        version: str = model.split(":")[1]
        model_view_name: str = model_name + f" ({version})" if version == "latest" else model_name + f" ({version} Parameters)"
        llm_models[model_view_name] = model
    
    model_name_view = list(llm_models.keys())
    
    with st.sidebar:
        with st.container(height = 330, border = False):
            st.subheader("LLM Model")

            with st.expander("Model Selection"):
                selected_model = llm_models[st.selectbox("Model", options = model_name_view, key = "selected_model", index = default_model_index)]
                selected_embedding_model = llm_models[st.selectbox("Embedding Model", options = model_name_view, key = "embedding_model", index = default_embeding_model_index)]
            
            rag = LLM_Methods(embedding_model = selected_embedding_model)


            is_vector_db_loaded = ("vector_db" in st.session_state and st.session_state.vector_db is not None)
            st.toggle(
                "Use RAG",
                value = is_vector_db_loaded,
                key = "use_rag",
                disabled = not is_vector_db_loaded
            )
            
            # st.divider()
            st.subheader("RAG Sources")
            
            # File upload input for RAG with documents
            with st.expander("Document Upload"):
                st.file_uploader(
                    "🗐 Upload a document",
                    type = ["pdf", "txt", "docx", "md", "xlsx", "pptx"],
                    accept_multiple_files = True,
                    on_change = rag.load_doc_to_db,
                    key = "rag_docs",
                )
                
                # URL input for RAG with websites
                st.text_input(
                    "🌐︎ Introduce a URL",
                    placeholder = "https://example.com",
                    on_change = rag.load_url_to_db,
                    key = "rag_url",
                )
            
            with st.expander(f"📚 Rag Base ({0 if not is_vector_db_loaded else len(st.session_state.rag_sources)})"):
                st.write([] if not is_vector_db_loaded else [source for source in st.session_state.rag_sources])
            
        st.divider()

        st.write(f""":grey[Version: {os.path.split(os.path.dirname(__file__))[1]}]<br>
                    :grey[Hostname: {socket.gethostname()}]<br>
                    :grey[IP: {socket.gethostbyname(socket.gethostname())}]""", unsafe_allow_html=True)

        
    st.session_state.llm = ChatOllama(
        model = selected_model, 
        base_url = API_URL
        )

    message_container = st.container(height = 435, border = True)

    for message in st.session_state.messages:
        with message_container:
            with st.chat_message(message['role']):
                st.markdown(message["content"])

    if user_prompt := st.chat_input(f"Ask {st.session_state.selected_model.split(' ')[0].title()}"):
        user_input: dict[str, str] = {"role": "user", "content": user_prompt}
        st.session_state.messages.append(user_input)
        
        with message_container:
            with st.chat_message("user"):
                st.markdown(user_prompt)
                
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response: str = ""
                
                messages = [HumanMessage(content = msg["content"]) if msg["role"] == "user" else AIMessage(content = msg["content"]) for msg in st.session_state.messages]
                
                with st.spinner("Generating response..."):
                    if not st.session_state.use_rag:
                        st.write_stream(rag.stream_llm_response(st.session_state.llm, messages))
                    else:
                        st.write_stream(rag.stream_llm_rag_response(st.session_state.llm, messages))
        





