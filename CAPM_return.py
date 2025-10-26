import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import date
import capm_function as capm

# Streamlit settings
st.set_page_config(page_title="CAPM Calculator", page_icon="📊", layout="wide")
st.title("📊 Capital Asset Pricing Model (CAPM) Calculator")

# -----------------------------
# Input section
# -----------------------------
col1, col2 = st.columns(2)
with col1:
    stock_list = st.multiselect(
        "Select stocks:",
        ['AAPL', 'MSFT', 'AMZN', 'GOOGL', 'META', 'NFLX', 'NVDA', 'TSLA'],
        default=['AAPL', 'MSFT', 'AMZN', 'GOOGL']
    )
with col2:
    years = st.number_input("Years of data:", min_value=1, max_value=10, value=3)

end = date.today()
start = date(end.year - years, end.month, end.day)

# -----------------------------
# Correct S&P 500 Data Retrieval
# -----------------------------
SP500 = yf.download('^GSPC', start=start, end=end, progress=False, multi_level_index=False)
SP500 = SP500[['Close']].rename(columns={'Close': 'SP500'})
SP500.reset_index(inplace=True)

# -----------------------------
# Stock data download
# -----------------------------
stock_df = pd.DataFrame()
for stock in stock_list:
    data = yf.download(stock, start=start, end=end, progress=False, multi_level_index=False)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    stock_df[stock] = data['Close']

stock_df.reset_index(inplace=True)

# -----------------------------
# Merge with SP500
# -----------------------------
merged_df = pd.merge(stock_df, SP500, on='Date', how='inner')

# -----------------------------
# Display merged data
# -----------------------------
col1, col2 = st.columns([1, 1])
with col1:
    st.markdown("### DataFrame Head")
    st.dataframe(merged_df.head(), use_container_width=True)
with col2:
    st.markdown("### DataFrame Tail")
    st.dataframe(merged_df.tail(), use_container_width=True)

# -----------------------------
# Visualization
# -----------------------------
col1, col2 = st.columns([1, 1])
with col1:
    st.markdown('### Prices of All Stocks')
    st.plotly_chart(capm.interactive_plot(merged_df))
with col2:
    st.markdown('### Normalized Prices of All Stocks')
    st.plotly_chart(capm.interactive_plot(capm.normalize_prices(merged_df)))

# -----------------------------
# CAPM Calculations
# -----------------------------
stock_daily_returns = capm.daily_returns(merged_df)

st.write("### Stock Daily Returns (Preview)")
st.dataframe(stock_daily_returns.head())

beta = {}
alpha = {}

for i in stock_daily_returns.columns:
    if i not in ['Date', 'SP500']:
        b, a = capm.calculate_beta(stock_daily_returns, i)
        beta[i] = b
        alpha[i] = a

# Beta values
beta_df = pd.DataFrame({
    'Stock': list(beta.keys()),
    'Beta Value': [round(v, 2) for v in beta.values()]
})

with col1:
    st.markdown('### Calculated Beta Values')
    st.dataframe(beta_df, use_container_width=True)

# CAPM Expected Returns
rf = 0  # risk-free rate
rm = stock_daily_returns['SP500'].mean() * 252

returns_df = pd.DataFrame()
returns_df['Stock'] = list(beta.keys())
returns_df['Return Values'] = [round(rf + b * (rm - rf), 2) for b in beta.values()]

with col2:
    st.markdown('### Expected Returns Using CAPM')
    st.dataframe(returns_df, use_container_width=True)
