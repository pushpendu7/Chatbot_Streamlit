import uuid
import ollama
import logging
import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from rag_methods import RAG_Methods

logger = logging.getLogger(__name__)

DB_DOC_LIMIT = 10
API_URL = "http://127.0.0.1:11434/"

def available_models():
    ollama_client = ollama.Client()
    llm = ollama_client.list()
    model_list = [i['model'] for i in llm['models']]
    return model_list

MODELS = available_models()

st.set_page_config(
    page_title = f"GenAI Assistant",
    page_icon = "🤖",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

st.title("🤖 GenAI Assistant", anchor = False)

# Header
#st.html("""<h2 style="text-align: center;">🤖 AI Assistant</h2>""")

cols4 = st.columns([9, 1])


with cols4[0]:
    st.subheader("Context based Generative AI Assistant [RAG - Retrieval Augmented Generation]", divider = "red", anchor = False)
with cols4[1]:
    st.button("Clear Chat", on_click = lambda: st.session_state.messages.clear(), type = "primary")
    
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


with st.sidebar:
    with st.container(height = 430, border = False):
        cols0 = st.columns(3)
        with cols0[0]:
            st.subheader("⚙️ Settings")

        selected_model = st.selectbox("Model", options = MODELS, key = "selected_model")
        rag = RAG_Methods(model = selected_model)
        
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
        
        with st.expander("Advanced Configuration", icon = "🛠"):
            cols1 = st.columns(2)
            with cols1[0]:
                with st.popover(f"Temperature {'(' + str(st.session_state.temperature) + ')' if 'temperature' in st.session_state else ''}"):
                    st.slider("Temperature", min_value = 0.0, max_value = 2.0, step = 0.1, key = "temperature")
            with cols1[1]:
                with st.popover(f"Top-k {'(' + str(st.session_state.topk) + ')' if 'topk' in st.session_state else ''}"):
                    st.number_input("Top-k Value", step = 1, key = "topk")
            with st.popover(f"Top-p {'(' + str(st.session_state.topp) + ')' if 'topp' in st.session_state else ''}"):
                st.slider("Top-p Value", min_value = 0.0, max_value = 1.0, step = 0.1, key = "topp")
            

        cols2 = st.columns(3)
        with cols2[0]:
            is_vector_db_loaded = ("vector_db" in st.session_state and st.session_state.vector_db is not None)
            st.toggle(
                "Use RAG",
                value = is_vector_db_loaded,
                key = "use_rag",
                disabled = not is_vector_db_loaded
            )
            with cols2[2]:
                st.button("Reset", type = "secondary", icon = "♻", key = "reset", use_container_width = True)
        
        if st.session_state.reset:
            del st.session_state.temperature
            del st.session_state.topk
            del st.session_state.topp
        
        st.divider()
        st.subheader("RAG Sources")
        
        # File upload input for RAG with documents
        st.file_uploader(
            "📄 Upload a document",
            type = ["pdf", "txt", "docx", "md"],
            accept_multiple_files = True,
            on_change = rag.load_doc_to_db,
            key = "rag_docs",
        )
        
        # URL input for RAG with websites
        st.text_input(
            "🌐 Introduce a URL",
            placeholder = "https://example.com",
            on_change = rag.load_url_to_db,
            key = "rag_url",
        )
        
        with st.expander(f"📚 Rag Base ({0 if not is_vector_db_loaded else len(st.session_state.rag_sources)})"):
            st.write([] if not is_vector_db_loaded else [source for source in st.session_state.rag_sources])
        
        st.divider()

# def load_css():
#     with open('style.css', 'r') as style:
#         css = f"<style>{style.read()}</style>"
#         st.markdown(css, unsafe_allow_html = True)

# load_css()

# Main Chat App
# if "temperature" not in st.session_state:
#     st.session_state.temperature = None
# st.session_state.topk = None if "topk" not in st.session_state else st.session_state.topk
# st.session_state.topp = None if "topp" not in st.session_state else st.session_state.topp

st.session_state.llm = ChatOllama(
    model = selected_model, 
    base_url = API_URL, 
    #temperature = None if "temperature" not in st.session_state else st.session_state.temperature
    )

message_container = st.container(height = 400, border = True)


st.markdown(
    """
<style>
    .st-emotion-cache-janbn0 {
        width: fit-content;
        max-width: 90%;
        align-self: flex-end;
        flex-direction: row-reverse;
        text-align: right;
        border-radius: 0.5rem 0.5rem 0 0.5rem;
        transition: all 1s ease;
    }
    .st-emotion-cache-4oy321 {
        width: 90%;
        align-self: flex-start;
        text-align: left;
        gap: 0.5rem;
        padding: 1rem;
        border-radius: 0.5rem 0.5rem 0.5rem 0;
        background-color: rgb(84 108 122 / 50%);
        transition: all 1s ease;
    }
</style>
""",
    unsafe_allow_html=True,
)

for message in st.session_state.messages:
    with message_container:
        with st.chat_message(message['role']):
            # div = f"""
            # <div class="chat-row {"" if message["role"] == "assistant" else "row-reverse"}>
            #     <div>{message["content"]}</div>
            # </div>
            # """
            st.markdown(message["content"])


if user_prompt := st.chat_input(f"Ask {st.session_state.selected_model}"):
    user_input = {"role": "user", "content": user_prompt}
    st.session_state.messages.append(user_input)
    
    with message_container:
        with st.chat_message("user"):
            st.markdown(user_prompt)
            
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            messages = [HumanMessage(content = msg["content"]) if msg["role"] == "user" else AIMessage(content = msg["content"]) for msg in st.session_state.messages]
            
            if not st.session_state.use_rag:
                with st.spinner("Generating response..."):
                    st.write_stream(rag.stream_llm_response(st.session_state.llm, messages))
            else:
                with st.spinner("Generating response..."):
                    st.write_stream(rag.stream_llm_rag_response(st.session_state.llm, messages))
        





