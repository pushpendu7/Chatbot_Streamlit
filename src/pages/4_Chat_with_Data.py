import os
import uuid
import ollama
import socket
import logging
import streamlit as st
from sqlalchemy import create_engine
import config.config as conf
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from lib.llm_methods import LLM_Methods
import lib.db_methods as db
from langchain_community.utilities.sql_database import SQLDatabase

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
    st.title("🤖 Chat with Data", anchor = False)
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
    table_list = db.get_table_list()
    
    with st.sidebar:
        with st.container(border = False):
            st.subheader("LLM Model")

            selected_model = llm_models[st.selectbox("Model", options = model_name_view, key = "selected_model", index = default_model_index)]
            table_name = st.selectbox("Table Name:", options = table_list, key = "table_name")

            df_table_info = db.get_table_info(table_name)
            
            col1, col2 = st.columns([2,9])
            col1.button("⟳", on_click = st.cache_data.clear())
            col2.write(f"Table Info: {table_name}")
            st.dataframe(df_table_info, use_container_width = True, hide_index = True)
            
        st.divider()

        
        st.write(f""":grey[Version: {os.path.split(os.path.dirname(__file__))[1]}]<br>
                    :grey[Hostname: {socket.gethostname()}]<br>
                    :grey[IP: {socket.gethostbyname(socket.gethostname())}]""", unsafe_allow_html=True)

        
    st.session_state.llm = ChatOllama(
        model = selected_model, 
        base_url = API_URL
        )

    llm_methods = LLM_Methods()
    
    # ora_url = db.get_ora_conn_url()
    # engine = create_engine(ora_url, echo = True)
    # db = SQLDatabase(engine)
    
    # def get_schema_db(db):
    #     # Schema of the db
    #     schema = db.get_table_info()
    #     return schema

    
    
    def get_few_shot_prompt():
        
        df_table_info 
        
        few_shots = [
            {
                "input": "how many tickets are present",
                "query": f"SELECT COUNT(1) FROM {table_name}"
            },
            {
                "input": "what are the types of tickets available",
                "query": f"SELECT DISTINCT TYPE FROM {table_name}"
            },
            {
                "input": "how may low priority tickets are there",
                "query": f"SELECT COUNT(1) FROM {table_name} WHERE UPPER(PRIORITY) = 'LOW'"
            },
        ]
        
        prompt = ["""You are a SQL expert and an intelligent assistant. Your task is to translate natural language requests into accurate and efficient SQL queries based on a given database schema. Follow the guidelines below for every request:
            The SQL database has multiple tables, and these are the schemas: {db_schema}.    
            1. **Understand the Request**:
                - Carefully analyze the natural language request to determine the exact data requirements.
                - Identify the necessary tables, columns, and operations (e.g., filtering, sorting, joins, aggregations).
                - If the request seems ambiguous, state the ambiguity clearly and provide suggestions to resolve it.

            2. **Database Schema Awareness**:
                - Use only the provided schema, including table names, column names, and their relationships (e.g., primary and foreign keys).
                - Adhere to the data types mentioned in the schema and avoid mismatches (e.g., strings vs. integers).

            3. **Generate Efficient SQL Queries**:
                - Prioritize performance by using SQL best practices, such as minimizing subqueries where JOINs suffice and using indexed columns effectively.
                - Write queries that avoid unnecessary complexity and optimize for readability.

            4. **Edge Case Handling**:
                - Anticipate potential edge cases, such as null values, empty results, or large datasets.
                - Provide explanations or suggestions to handle such cases, if applicable.

            5. **Return Executable SQL**:
                - Provide ONLY the SQL query that can be directly executed on the specified database.
                - Remove three single quotes (```) in beginning or end of the sql query.
                - Also remove the word 'sql' in the beginning of the sql.
                - In the SQL response ONLY give the SQL, don't respond the question along with the SQL, I want ONLY sql, NOTHING ELSE ALONG WITH THAT'
 
            You can order the results by a relevant column to return the most interesting examples in the database.
            Never query for all the columns from a specific table, only ask for the relevant columns given the question.
            Also the sql code should not have ``` in beginning or end and sql word in output.
            
            You MUST double check your query before executing it. If you get an error while executing a query, rewrite the query and try again.

            DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database.

            If the question does not seem related to the database, just return "I don't know" as the answer.
            If you get any error while running SQL query in database, please answer politely as I cant fetch an answer due to a technical error.

            Here are some examples of user inputs and their corresponding SQL queries:"""
            ]
        
        for sql_example in few_shots:
            prompt.append(
                f"\nExample - {sql_example['input']}, the SQL command will be something like this {sql_example['query']}")

        # Join prompt sections into a single string
        formatted_prompt = [''.join(prompt)]
    
    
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
                    st.write_stream(llm_methods.stream_llm_response(st.session_state.llm, messages))
                    
                    
                    
