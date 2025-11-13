import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

def load_aggregated_data():
    """Load all aggregated data"""
    data_files = {
        'daily_avg_close': 'data/aggregates/agg1.parquet',
        'sector_avg_volume': 'data/aggregates/agg2.parquet', 
        'daily_returns': 'data/aggregates/agg3.parquet'
    }
    
    data = {}
    for name, filepath in data_files.items():
        try:
            data[name] = pd.read_parquet(filepath)
            if 'trade_date' in data[name].columns:
                data[name]['trade_date'] = pd.to_datetime(data[name]['trade_date'])
        except Exception as e:
            st.warning(f"Failed to load {name}: {e}")
    
    return data

def setup_sidebar_filters(data):
    """Setup sidebar filters"""
    st.sidebar.title("Filters")
    
    filters = {}
    
    if 'daily_avg_close' in data:
        min_date = data['daily_avg_close']['trade_date'].min()
        max_date = data['daily_avg_close']['trade_date'].max()
        
        date_range = st.sidebar.date_input(
            "Select Date Range",
            [min_date, max_date],
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            filters['start_date'] = pd.to_datetime(date_range[0])
            filters['end_date'] = pd.to_datetime(date_range[1])
        else:
            filters['start_date'] = min_date
            filters['end_date'] = max_date
        
        tickers = data['daily_avg_close']['ticker'].unique()
        selected_tickers = st.sidebar.multiselect(
            "Select Tickers",
            options=tickers,
            default=tickers[:5] if len(tickers) > 5 else tickers
        )
        filters['selected_tickers'] = selected_tickers
    
    return filters

def apply_filters(data, filters):
    """Apply filters to data"""
    filtered_data = {}
    
    for name, df in data.items():
        filtered_df = df.copy()
    
        if 'trade_date' in filtered_df.columns and 'start_date' in filters:
            filtered_df = filtered_df[
                (filtered_df['trade_date'] >= filters['start_date']) & 
                (filtered_df['trade_date'] <= filters['end_date'])
            ]
        
        if 'ticker' in filtered_df.columns and 'selected_tickers' in filters:
            if filters['selected_tickers']:
                filtered_df = filtered_df[filtered_df['ticker'].isin(filters['selected_tickers'])]
        
        filtered_data[name] = filtered_df
    
    return filtered_data

def create_visualizations(data, filters):
    """Create visualizations"""
    
    st.title("Stock Market Analysis Dashboard")
    
    # Key Metrics
    st.subheader("Key Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if 'daily_avg_close' in data:
            unique_tickers = data['daily_avg_close']['ticker'].nunique()
            st.metric("Number of Tickers", unique_tickers)
    
    with col2:
        if 'sector_avg_volume' in data:
            avg_volume = data['sector_avg_volume']['avg_volume'].mean()
            st.metric("Average Volume", f"{avg_volume:,.0f}")
    
    with col3:
        if 'daily_returns' in data:
            avg_return = data['daily_returns']['daily_return'].mean() * 100
            st.metric("Average Daily Return", f"{avg_return:.2f}%")
    
    # Price Trends
    st.subheader("Price Trends")
    
    if 'daily_avg_close' in data and not data['daily_avg_close'].empty:

        fig1 = px.line(
            data['daily_avg_close'],
            x='trade_date',
            y='avg_close_price',
            color='ticker',
            title='Daily Average Closing Price by Ticker'
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    # Volume Analysis
    st.subheader("Volume Analysis")
    
    if 'sector_avg_volume' in data and not data['sector_avg_volume'].empty:
        fig2 = px.bar(
            data['sector_avg_volume'],
            x='sector',
            y='avg_volume',
            title='Average Volume by Sector'
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Returns Analysis
    st.subheader("Returns Analysis")
    
    if 'daily_returns' in data and not data['daily_returns'].empty:

        fig3 = px.box(
            data['daily_returns'],
            x='ticker',
            y='daily_return',
            title='Daily Returns Distribution by Ticker'
        )
        st.plotly_chart(fig3, use_container_width=True)

def main():
    """Main function to run Streamlit app"""
    st.set_page_config(
        page_title="Stock Market Analysis",
        page_icon="📈",
        layout="wide"
    )
    
    # Load data
    with st.spinner("Loading data..."):
        data = load_aggregated_data()
    
    if not data:
        st.error("Failed to load aggregated data")
        return
    
    # Setup filters
    filters = setup_sidebar_filters(data)
    
    # Apply filters
    filtered_data = apply_filters(data, filters)
    
    # Create visualizations
    create_visualizations(filtered_data, filters)

if __name__ == "__main__":
    main()