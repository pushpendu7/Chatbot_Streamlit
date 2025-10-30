import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# Create an input widget for Excel file upload
uploaded_file = st.file_uploader('Please select your bank statement in Excel', type=['xlsx'])

if uploaded_file:
    # Read the Excel file into a DataFrame
    df = pd.read_excel(uploaded_file, sheet_name = "Details", skiprows = [0])

    # Clean and format date column
    df['Date'] = pd.to_datetime(df['Date'])

    # Convert values to numeric data types for easier analysis
    numeric_cols = ['Withdrawal Amt.', 'Deposit Amt.']
    for col in numeric_cols:
        if col not in df.columns:
            continue
        df[col] = pd.to_numeric(df[col])

    # Convert date column to year and month for better visualization
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month

    st.title("Bank Statement Analyzer")

    # Display table with debits and credits
    debit_credit_df = df.groupby('Transaction').agg({'Withdrawal Amt.': 'sum', 'Deposit Amt.': 'sum'}).reset_index()
    st.subheader('Debits and Credits')
    st.write(debit_credit_df)

    # Yearly spending and earnings
    yearly_spending_earnings_df = df.groupby('Year')[['Withdrawal Amt.', 'Deposit Amt.']].sum().reset_index()
    st.subheader('Yearly Spending and Earnings')
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(yearly_spending_earnings_df['Year'], yearly_spending_earnings_df['Withdrawal Amt.'])
    ax.set_title('Total Withdrawals by Year')
    ax.set_xlabel('Year')
    ax.set_ylabel('Amount ($)')
    st.pyplot(fig)

    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(yearly_spending_earnings_df['Year'], yearly_spending_earnings_df['Deposit Amt.'])
    ax.set_title('Total Deposits by Year')
    ax.set_xlabel('Year')
    ax.set_ylabel('Amount ($)')
    st.pyplot(fig)

    # Monthly spending and earnings
    monthly_spending_earnings_df = df.groupby('Month')[['Withdrawal Amt.', 'Deposit Amt.']].sum().reset_index()
    st.subheader('Monthly Spending and Earnings')
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(monthly_spending_earnings_df['Month'], monthly_spending_earnings_df['Withdrawal Amt.'])
    ax.set_title('Total Withdrawals by Month')
    ax.set_xlabel('Month')
    ax.set_ylabel('Amount ($)')
    st.pyplot(fig)

    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(monthly_spending_earnings_df['Month'], monthly_spending_earnings_df['Deposit Amt.'])
    ax.set_title('Total Deposits by Month')
    ax.set_xlabel('Month')
    ax.set_ylabel('Amount ($)')
    st.pyplot(fig)

    # Category-wise expenditure
    category_wise_expenditure_df = df.groupby(['CATEGORY', 'SUB CATEGORY'])[['Withdrawal Amt.']].sum().reset_index()
    st.subheader('Category-wise Expenditure')
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(category_wise_expenditure_df['CATEGORY'], category_wise_expenditure_df['Withdrawal Amt.'])
    ax.set_title('Total Withdrawals by Category')
    ax.set_xlabel('Category')
    ax.set_ylabel('Amount ($)')
    st.pyplot(fig)

    # Other relevant analytics dashboards
    mode_wise_expenditure_df = df.groupby(['MODE'])[['Withdrawal Amt.']].sum().reset_index()
    st.subheader('Mode-wise Expenditure')
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(mode_wise_expenditure_df['MODE'], mode_wise_expenditure_df['Withdrawal Amt.'])
    ax.set_title('Total Withdrawals by Mode')
    ax.set_xlabel('Mode')
    ax.set_ylabel('Amount ($)')
    st.pyplot(fig)