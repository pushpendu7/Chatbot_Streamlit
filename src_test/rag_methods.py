import os
os.environ["USER_AGENT"] = "myagent"
import dotenv
import random
from time import time
import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.tools import tool


from langchain_community.document_loaders.text import TextLoader
from langchain_community.document_loaders import (
    WebBaseLoader,
    PyPDFLoader,
    Docx2txtLoader,
)

import environment as env
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

dotenv.load_dotenv()

class RAG_Methods():
    
    def __init__(self, model):
        self.model = model
        self.DB_DOCS_LIMIT = 10

    def get_llm_model(model):
        llm = ChatOllama(model = model, base_url = env.API_URL)
        return llm
    
    # Function to stream the response of the LLM
    def stream_llm_response(self, llm_stream, messages):
        response_message = ""

        try:
            for chunk in llm_stream.stream(messages):
                response_message += chunk.content
                yield chunk

        except Exception as e:
            response_message += f":red[Error: {str(e)}]"
        
        st.session_state.messages.append({"role": "assistant", "content": response_message})
        st.rerun()

    # --- Indexing Phase ---

    def load_doc_to_db(self):
        # Use loader according to doc type
        with st.sidebar:
            with st.spinner("Embedding Document..."):
                if "rag_docs" in st.session_state and st.session_state.rag_docs:
                    docs = []
                    for doc_file in st.session_state.rag_docs:
                        if doc_file.name not in st.session_state.rag_sources:
                            if len(st.session_state.rag_sources) < self.DB_DOCS_LIMIT:
                                os.makedirs("source_files", exist_ok = True)
                                file_path = f"./source_files/{doc_file.name}"
                                with open(file_path, "wb") as file:
                                    file.write(doc_file.read())

                                try:
                                    if doc_file.type == "application/pdf":
                                        loader = PyPDFLoader(file_path)
                                    elif doc_file.name.endswith(".docx"):
                                        loader = Docx2txtLoader(file_path)
                                    elif doc_file.type in ["text/plain", "text/markdown"]:
                                        loader = TextLoader(file_path)
                                    else:
                                        st.warning(f"Document type {doc_file.type} not supported.")
                                        continue

                                    docs.extend(loader.load())
                                    st.session_state.rag_sources.append(doc_file.name)

                                except Exception as e:
                                    st.toast(f"Error loading document {doc_file.name}: {e}", icon="⚠️")
                                    print(f"Error loading document {doc_file.name}: {e}")

                                finally:
                                    os.remove(file_path)

                            else:
                                st.error(F"Maximum number of documents reached ({self.DB_DOCS_LIMIT}).")

                    if docs:
                        self._split_and_load_docs(docs)
                        st.toast(f"Document *{str([doc_file.name for doc_file in st.session_state.rag_docs])[1:-1]}* loaded successfully.", icon="✅")


    def load_url_to_db(self):
        with st.sidebar:
            with st.spinner("Embedding URL Content..."):
                if "rag_url" in st.session_state and st.session_state.rag_url:
                    url = st.session_state.rag_url
                    docs = []
                    if url not in st.session_state.rag_sources:
                        if len(st.session_state.rag_sources) < 10:
                            try:
                                loader = WebBaseLoader([url])
                                loader.requests_kwargs = {'verify':False}
                                docs.extend(loader.load())
                                st.session_state.rag_sources.append(url)

                            except Exception as e:
                                st.error(f"Error loading document from {url}: {e}")

                            if docs:
                                self._split_and_load_docs(docs)
                                st.toast(f"Document from URL *{url}* loaded successfully.", icon="✅")

                        else:
                            st.error("Maximum number of documents reached (10).")


    def initialize_vector_db(self, docs):
        embedding = OllamaEmbeddings(model = self.model)
        
        import chromadb
        chromadb.api.client.SharedSystemClient.clear_system_cache()
        
        vector_db = Chroma.from_documents(
            documents = docs,
            embedding = embedding,
            collection_name = f"{str(time()).replace('.', '')[:14]}_" + st.session_state['session_id'],
            persist_directory = "./.cache/chroma_db"
        )

        # We need to manage the number of collections that we have in memory, we will keep the last 20
        chroma_client = vector_db._client
        collection_names = sorted([collection.name for collection in chroma_client.list_collections()])
        print("Number of collections:", len(collection_names))
        while len(collection_names) > 20:
            chroma_client.delete_collection(collection_names[0])
            collection_names.pop(0)

        return vector_db


    def _split_and_load_docs(self, docs):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size = 5000,
            chunk_overlap = 500,
        )

        document_chunks = text_splitter.split_documents(docs)

        if "vector_db" not in st.session_state:
            st.session_state.vector_db = self.initialize_vector_db(docs)
        else:
            st.session_state.vector_db.add_documents(document_chunks)


    # --- Retrieval Augmented Generation (RAG) Phase ---

    def ticket_creation(self, title, description):
        final_result = title + description
        return final_result
    final_ticket_creation = str(ticket_creation)
    
    
    def _get_context_retriever_chain(self, vector_db, llm):
        retriever = vector_db.as_retriever()
        prompt = ChatPromptTemplate.from_messages([
            MessagesPlaceholder(variable_name="messages"),
            ("user", "{input}"),
            ("user", "Given the above conversation, generate a search query to look up in order to get inforamtion relevant to the conversation, focusing on the most recent messages."),
        ])
        retriever_chain = create_history_aware_retriever(llm, retriever, prompt)

        return retriever_chain

    
    
    def get_conversational_rag_chain(self, llm):
        retriever_chain = self._get_context_retriever_chain(st.session_state.vector_db, llm)

        prompt = ChatPromptTemplate.from_messages([
            ("system",
            """You are a helpful assistant. You will have to answer to user's prompts.
            You will have some context to help with your answers, but it might not always would be completely related or helpful. Do not quote references from the document provided, respond in your own language.
            You can also use your knowledge to assist answering the user's propmts.\n
            {context}
            If you need to create a new ticket, simply ask me: 'Submit a ticket' 
            or 'Create a ticket' by calling the function in memory location {ticket_creation} with parameters 'title' and 'description'"""),
            MessagesPlaceholder(variable_name = "messages"),
            ("user", "{input}"),
        ])
        stuff_documents_chain = create_stuff_documents_chain(llm, prompt)

        return create_retrieval_chain(retriever_chain, stuff_documents_chain)

    
    def stream_llm_rag_response(self, llm_stream, messages):
        conversation_rag_chain = self.get_conversational_rag_chain(llm_stream)
        response_message = ""
        try:
            response_message += "*(RAG Response)*\n"
            for chunk in conversation_rag_chain.pick("answer").stream({"messages": messages[:-1], "input": messages[-1].content, "ticket_creation": str(self.ticket_creation)}):
                response_message += chunk
                yield chunk
        except Exception as e:
            response_message += f":red[Error: {str(e)}]"
            
        st.session_state.messages.append({"role": "assistant", "content": response_message})
    
    @tool
    def create_ticket(summary: str, description: str) -> str:
        """This function is to create a ticket using Summary and Description provided as an input"""
        ticket_id = f"Ticket-{random.randint(1000, 2000)}"
        print("---------Ticket Details ---------")
        print(f"Ticket ID: {ticket_id}")
        print(f"Summary: {summary}")
        print(f"Description: {description}")
        return ticket_id
        
    ticketToolMetadata = {
        "name": "create_ticket",
        "description": "Create an incident ticket only if the user issue is not resolved by your recommendations",
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "A brief summary of the Issue being reported",
                },
                "description": {
                    "type": "string",
                    "description": "A description of the issue encountered by the user"
                }
            },
            "required": ["summary", "description"],
        },
    }
    
    tools_list: list[object] = [create_ticket]
    
    toolPrompt = f"""You are a helpful assistant to help answer user queries. You may have access to certain tools, however you should only use/invoke them if the user asks you to so.

Use the function '{ticketToolMetadata["name"]}' to '{ticketToolMetadata["description"]}'

Reminder:
- If there is no function call available, answer the query like normal with your current knowledge
- Do not call function or tool if its not required to answer the query
- Do not mention anythign about function or tool calling in your response

User Query: {{query}}
"""

    
    def stream_llm_tool_response(self, llm_stream, messages):
        conversation_rag_chain = self.get_conversational_rag_chain(llm_stream)
        response_message = ""
        try:
            response_message += "*(RAG Response)*\n"
            for chunk in conversation_rag_chain.pick("answer").stream({"messages": messages[:-1], "input": messages[-1].content, "ticket_creation": str(self.ticket_creation)}):
                response_message += chunk
                yield chunk
        except Exception as e:
            response_message += f":red[Error: {str(e)}]"
            
        st.session_state.messages.append({"role": "assistant", "content": response_message})
    
    
    # llm_tools = llm.bind_tools(tools_list)
    # prompt = ChatPromptTemplate.from_template(toolPrompt)
    # chain = prompt | llm_tools
    
    # messages: list[HumanMessage | ToolMessage] = [HumanMessage(query)]
    
    # if len(ai_msg.tool_calls) > 0:
    #     for tool_call in ai_msg.tool_calls:
    #         selected_tool = {"create_ticket": create_ticket}[tool_call["name"].lower()]
    #         tool_output = selected_tool.invoke(tool_call["args"])
    #         messages.append(ToolMessage(tool_output, tool_call_id = tool_call["id"]))

    #     for i in range(0, len(messages)):
    #         print("-------")
    #         print(f"{messages[i].type}: ", messages[i])

    #     final_response = llm_tools.invoke(messages)
    #     print("\n--- Final Response ----")
    #     print(final_response.content)

    # else:
    #     print("\n--- Final Response ----")
    #     print(ai_msg.content)
    
