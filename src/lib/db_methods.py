import os
import yaml
import base64
import logging
import oracledb
import warnings
import pandas as pd
import streamlit as st
warnings.filterwarnings('ignore')



logger = logging.getLogger(__name__)

config_file_nm = "db_config.yaml"
db_config_file = f"{os.path.dirname(os.path.abspath(__file__))}/{config_file_nm}"

with open(db_config_file) as file:
    config = yaml.safe_load(file)

def base64_encode(string):
    base64_bytes = str(string).encode("ascii")
    encode_string_bytes = base64.b64encode(base64_bytes)
    encoded_string = encode_string_bytes.decode("ascii")
    return encoded_string

def base64_decode(encoded_string):
    base64_bytes = str(encoded_string).encode("ascii")
    decode_string_bytes = base64.b64decode(base64_bytes)
    decoded_string = decode_string_bytes.decode("ascii")
    return decoded_string

def get_oracle_config(param):
    database = "ORACLE"
    param_value = config[database][param]
    return param_value

def get_password():
    PASSWORD_ENCRYPT = get_oracle_config("PASSWORD_ENCRYPT")
    PASSWORD = base64_decode(PASSWORD_ENCRYPT)
    return PASSWORD

def get_dsn():
    dsn = oracledb.makedsn(host = HOSTNAME, port = PORT, sid = SID)
    return dsn

def get_ora_con():
    conn = oracledb.connect(user = USERNAME, password = get_password(), dsn = get_dsn())
    return conn

HOSTNAME = get_oracle_config("HOSTNAME")
PORT = get_oracle_config("PORT")
SID = get_oracle_config("SID")
USERNAME = get_oracle_config("USERNAME")
PASSWORD = get_password()

@st.cache_data
def get_data(query):
    ora_conn = get_ora_con()
    df = pd.read_sql(sql = query, con = ora_conn)
    return df

@st.cache_data
def get_table_list():
    query = "SELECT TABLE_NAME FROM USER_TABLES"
    df = get_data(query)
    table_list = df["TABLE_NAME"].to_list()
    return table_list

@st.cache_data
def get_table_info(table_name):
    query = f"SELECT COLUMN_NAME, DATA_TYPE FROM ALL_TAB_COLS WHERE TABLE_NAME = '{table_name}'"
    df = get_data(query)
    return df

def get_ora_conn_url():
    oracle_connection_string_fmt = ('oracle+cx_oracle://{username}:{password}@' + get_dsn())
    url = oracle_connection_string_fmt.format(username = USERNAME, password = PASSWORD)
    return url
