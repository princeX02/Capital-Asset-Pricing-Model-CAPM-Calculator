import plotly.express as px
import numpy as np
import pandas as pd

# Plot prices
def interactive_plot(df):
    if 'Date' not in df.columns:
        df = df.reset_index()
    fig = px.line()
    for col in df.columns[1:]:
        fig.add_scatter(x=df['Date'], y=df[col], name=col)
    fig.update_layout(width=450, margin=dict(l=20, r=20, t=30, b=20),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02,
                                  xanchor="right", x=1))
    return fig

# Normalize prices
def normalize_prices(df_2):
    df = df_2.copy()
    for col in df.columns[1:]:
        df[col] = df[col] / df[col].iloc[0]
    return df

# Daily returns
def daily_returns(df_2):
    df = df_2.copy()
    if 'Date' in df.columns:
        df.set_index('Date', inplace=True)
    df = df.pct_change() * 100
    df.fillna(0, inplace=True)
    df.reset_index(inplace=True)
    return df

# Calculate beta
def calculate_beta(stock_daily_returns, stock):
    b, a = np.polyfit(stock_daily_returns['SP500'], stock_daily_returns[stock], 1)
    return b, a
