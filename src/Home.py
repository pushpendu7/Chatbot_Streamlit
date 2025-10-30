import math
import logging
import streamlit as st
from pathlib import Path
import config.environment as env
import config.config as conf

logger = logging.getLogger(__name__)


# Set Page Config
st.set_page_config(
    page_title = "GenAI Hub",
    page_icon = "🤖",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

CSS_FILE = conf.HOME_PAGE_CSS
PAGE_DIR = env.PAGE_DIR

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

st.header("AI Agents", anchor = False, divider = "red")

apps = [
    {"name": "GenAI Assistant",
     "description": "Meet the conversational hub: a general purpose powerful LLM that combines language understanding with creative spark. Ask questions, get explanations, generate ideas, or simply chat about life. This AI is here to listen, learn, and respond in a helpful, human-like way.",
     "page": "1_AI_Assistant.py",
     "image_icon": "Robot.ico",
     "status": "completed",
     "key": "gai"
     },
    {"name": "RAG Assistant",
     "description": "RAG enabled chatbot which can be augmented with additional knowledge base for contextual response",
     "page": "2_RAG_Assistant.py",
     "image_icon": "RAG_Chatbot.png",
     "status": "completed",
     "key": "rag"
     },
    {"name": "Smart Resource Calculator",
     "description": "Get an recommendation on resource required for a given workload",
     "page": "3_Smart_Resource_Calculator.py",
     "image_icon": "Smart_Resource_Calculator.webp",
     "status": "completed",
     "key": "src"
     },
    {"name": "Chat with Data",
     "description": "Get insights and information from a database without writing queries. Chatting directly with a database table",
     "page": "4_Chat_with_Data.py",
     "image_icon": "Chat_with_Data.png",
     "status": "completed",
     "key": "cd"
     },
    {"name": "Code Converter",
     "description": "Convert BTEQ code to Spark SQL",
     "page": "5_Code_Converter.py",
     "image_icon": "code_converter.png",
     "status": "wip",
     "key": "cdcon"
     },
    {"name": "Data Anomaly Detector (DAD)",
     "description": "Identify row and column level data mismatches between source and target tables",
     "page": "6_Data_Anomaly_Detector.py",
     "image_icon": "dad.png",
     "status": "wip",
     "key": "dad"
     },
]

no_of_apps = len(apps)
app_grid_cols = 4
app_grid_rows = math.ceil(no_of_apps/app_grid_cols)
tile_height = 285
image_width = 50


app_num = 0
for row in range(app_grid_rows):
    st_cols = st.columns(app_grid_cols)
    for col in range(app_grid_cols):
        if app_num > no_of_apps - 1:
            break
        with st_cols[col].container(border = True, height = tile_height):
            
            # Image
            st.image(image = str(Path(env.ASSETS_DIR, apps[app_num]["image_icon"])), width = image_width)
            
            # App Title
            st.subheader(apps[app_num]["name"], divider = "grey", anchor = False)
            # st.page_link(page = Path(PAGE_DIR, apps[app_num]["page"]), label = f'# {apps[app_num]["name"]}', use_container_width = True)
            
            # App Description
            desc_col = st.columns(1)
            with desc_col[0].container(border = False, height = int(0.18 * tile_height)):
                st.markdown(f'<span style="font-size: 16px; text-align: center;">{apps[app_num]["description"]}</span>', unsafe_allow_html = True)
            
            # App Launch Button
            if st.button("Launch", key = f"app_{app_num}"):
                st.switch_page(Path(PAGE_DIR, apps[app_num]["page"]))
            
            app_num += 1
    