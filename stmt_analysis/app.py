import os
import uuid
import logging
from pathlib import Path
import streamlit as st
import pandas as pd


logger = logging.getLogger(__name__)



# Set Page Config
st.set_page_config(
    page_title = "Statement Analysis",
    page_icon = "💸",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

BASE_DIR = Path(__file__).parent
file_path = Path(BASE_DIR, "statements")

def list_dir(dir):
    files = [f for f in os.listdir(dir) if os.path.isfile(os.path.join(dir, f))]
    return files

def read_excel(file, sheet = None):
    df = pd.read_excel(file, sheet_name = sheet, skiprows = [0])
    return df

file_list = list_dir(file_path)

file = st.selectbox("File", file_list)

df = read_excel(Path(file_path, file), "Details")

df.set_index("Date", inplace=True)

# df["Month"] = pd.DatetimeIndex(df['Date']).strftime('%B')
# df["Year"] = pd.DatetimeIndex(df['Date']).year

# df["YYMM"] = df["Year"].astype(str) + " - " + df["Month"]

# df1 = df.groupby(["Year", "Month"], as_index = False)[["Withdrawal Amt.", "Deposit Amt."]].sum()
# df1 = df.groupby(["YYMM"], as_index = False)[["Withdrawal Amt.", "Deposit Amt."]].sum()
df1 = df.groupby([df.index.year.values, df.index.month.values])[["Withdrawal Amt.", "Deposit Amt."]].sum()

st.dataframe(df1)

st.bar_chart(df1)

# st.bar_chart(df1, x="YYMM", y=["Withdrawal Amt.", "Deposit Amt."], stack = False, color = ["#00ff00", "#FF0000"])



# st.write(pd.DatetimeIndex(df['Date']).strftime('%B'))
