import yaml
import ollama
import logging
import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger(__name__)

with open('config.yaml', 'r') as config_file:
    conf = yaml.safe_load(config_file)

API_URL = conf["api"]["url"]
LLM_MODEL = conf['llm']['model']

def available_models():
    ollama_client = ollama.Client()
    llm = ollama_client.list()
    model_list = [i['model'] for i in llm['models']]
    return model_list

def select_model(name):
    local_models = available_models()
    model_list = [s for s in local_models if s.lower().startswith(name.lower())]
    try:
        if len(model_list) == 1:
            model_name = model_list[0]
            return model_name
        elif len(model_list) > 1:
            model_name = model_list[0]
            logger.warn(f"Multiple models found with name: '{name}': {model_list}")
            logger.info(f"Using model: '{model_name}'")
            return model_name
        else:
            raise Exception(f"No models found with name: '{name}'")
    except:
        logger.exception(f"Available models: {local_models}")



MODELS = available_models()
model = select_model(LLM_MODEL)
temperature = 0.5
llm = ChatOllama(model = model, base_url = API_URL)


def generate_response(query, context = []):
    template = """Use the following pieces of context to respond at the end.\n\n{context}\n\nPrompt: {query}"""
    prompt = ChatPromptTemplate.from_template(template)
    chain = prompt | llm
    response = chain.stream({"query": query,"context": context})
    return response

st.set_page_config(
    page_title = f"RAG Chatbot Assistant",
    page_icon = "🤖",
    layout = "centered",
    initial_sidebar_state = "expanded"
)


# Initialize chat session in streamlit 
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# Streamlit Page Title
selected_model = st.selectbox("Model", options = MODELS)
st.title(f"🤖 LLM AI Assistant", anchor = False)


# Display chat history
for message in st.session_state["chat_history"]:
    with st.chat_message(message['role']):
        st.markdown(message["content"])

# Input field ans user message
user_prompt = st.chat_input(f"Ask {selected_model}")

if user_prompt:
    st.chat_message("user").markdown(user_prompt)
    st.session_state["chat_history"].append({"role": "user", "content": user_prompt})

    # Send user message and get response
    with st.chat_message("assistant"):
        with st.spinner("Generating response..."):
            response = st.write_stream(generate_response(user_prompt, st.session_state["chat_history"]))

    st.session_state["chat_history"].append({"role": "assistant", "content": response})
    