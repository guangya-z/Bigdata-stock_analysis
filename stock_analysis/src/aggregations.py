# src/aggregations.py
import pandas as pd
import numpy as np
import os

def load_cleaned_data():
    # Load the cleaned data
    try:
        df = pd.read_parquet("data/cleaned/cleaned.parquet")
        print("Cleaned data loaded successfully!")
        return df
    except Exception as e:
        print(f"Failed to load cleaned data: {e}")
        return None

def create_aggregations(df):
    # Create aggregate analyses
    
    aggregations = {}
    
    # Aggregation 1: Daily Average Closing Price by Stock Code
    if 'ticker' in df.columns and 'close_price' in df.columns and 'trade_date' in df.columns:
        # Filter out null values and empty tickers
        valid_data = df[['trade_date', 'ticker', 'close_price']].dropna(subset=['ticker', 'close_price'])
        valid_data = valid_data[valid_data['ticker'].str.strip() != '']
        
        # Group and ensure no NaN values
        agg1 = valid_data.groupby(['trade_date', 'ticker'])['close_price'].mean().reset_index()
        agg1 = agg1.dropna(subset=['close_price'])
        agg1 = agg1.rename(columns={'close_price': 'avg_close_price'})
        aggregations['daily_avg_close'] = agg1
        print(f"Aggregation 1 Complete: Daily average closing price by stock symbol - {len(agg1)} rows")
    
    # Aggregate 2: Average Trading Volume by Industry
    if 'sector' in df.columns and 'volume' in df.columns:
        valid_data = df[['sector', 'volume']].dropna(subset=['sector', 'volume'])
        valid_data = valid_data[valid_data['sector'].str.strip() != '']
        agg2 = valid_data.groupby('sector')['volume'].mean().reset_index()
        agg2 = agg2.rename(columns={'volume': 'avg_volume'})
        aggregations['sector_avg_volume'] = agg2
        print(f"Aggregation 2 Complete: Average Trading Volume by Industry - {len(agg2)} rows")
    
    # Aggregate 3: Simple Daily Return by Stock Code
    if 'ticker' in df.columns and 'close_price' in df.columns and 'trade_date' in df.columns:
        # Filter null values and sort
        valid_data = df[['trade_date', 'ticker', 'close_price']].dropna(subset=['ticker', 'close_price'])
        valid_data = valid_data[valid_data['ticker'].str.strip() != '']
        df_sorted = valid_data.sort_values(['ticker', 'trade_date'])
        
        # Calculate the daily rate of return
        df_sorted['daily_return'] = df_sorted.groupby('ticker')['close_price'].pct_change()
        
        agg3 = df_sorted[['trade_date', 'ticker', 'daily_return']].dropna()
        aggregations['daily_returns'] = agg3
        print(f"Aggregation 3 Complete: Simple Daily Return by Stock Code - {len(agg3)} rows")
    
    return aggregations

def save_aggregations(aggregations):
    # Save the aggregation results to a Parquet file
    # Ensure directory exists
    os.makedirs("data/aggregates", exist_ok=True)
    
    for i, (name, agg_df) in enumerate(aggregations.items(), 1):
        filename = f"data/aggregates/agg{i}.parquet"
        agg_df.to_parquet(filename, index=False)
        print(f"Aggregate {i} Save to: {filename}")
        print(f"  - Shape: {agg_df.shape}")

def main():
    print("Begin aggregation analysis...")
    
    # Load the cleaned data
    df = load_cleaned_data()
    if df is None:
        return
    
    print(f"Available columns: {df.columns.tolist()}")
    print(f"data shape: {df.shape}")
    
    # Create Aggregation
    aggregations = create_aggregations(df)
    
    if aggregations:
        # Save Aggregated Results
        save_aggregations(aggregations)
        print("All aggregation analyses completed and saved!")
    else:
        print("Aggregation cannot be created. Please check the data columns.")

if __name__ == "__main__":
    main()