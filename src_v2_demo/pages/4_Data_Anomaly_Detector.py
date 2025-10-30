import streamlit as st


st.set_page_config(
    page_title = f"Data Anomaly Detector",
    page_icon = "🧾",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

st.title("🧾 Data Anomaly Detector")
st.subheader("Cater to your data quality needs", divider = "red", anchor = False)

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