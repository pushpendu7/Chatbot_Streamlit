import streamlit as st


st.set_page_config(
    page_title = f"Auto Triage",
    page_icon = "🛠️",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

st.title("🛠️ Auto Triage")
st.subheader("An AI assistant to provide recommendation on issues resolution and help raise a ticket", divider = "red", anchor = False)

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
