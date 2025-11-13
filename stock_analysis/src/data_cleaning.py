import pandas as pd
import numpy as np
from datetime import datetime
import re
import requests
import io
import os

def load_and_inspect_data():
    # download data from GitHub and perform basic inspection
    url = "https://raw.githubusercontent.com/gchandra10/filestorage/refs/heads/main/stock_market.csv" 
    try:
        # use requests to fetch the data
        response = requests.get(url, verify=False)
        response.raise_for_status()  
        
        # convert to DataFrame
        df = pd.read_csv(io.StringIO(response.text))
        print("download data successfully!")
    except Exception as e:
        print(f"Failed to download data: {e}")
        return None
    
    # basic inspection
    print(f"Data Shape: {df.shape}")
    print("\nThe first 5 rows of data:")
    print(df.head())
    print("\nData Information:")
    print(df.info())
    print("\nNull Value Statistics:")
    print(df.isnull().sum())
    print("\nData Description:")
    print(df.describe())
    return df

def normalize_column_names(df):
    # Convert column names to snake_case
    def to_snake_case(name):
        # remove special characters and spaces, convert to lowercase, and connect with underscores
        name = str(name).strip()
        name = re.sub(r'[^\w\s]', '', name)
        name = re.sub(r'\s+', '_', name)
        return name.lower()
    
    df.columns = [to_snake_case(col) for col in df.columns]
    print("Column standardization completed:")
    print(df.columns.tolist())
    return df

def trim_all_spaces(df):
    """Trim unwanted spaces from all columns"""
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].str.strip()
    print("All spaces trimmed")
    return df

def standardize_missing_values(df):
    # Handling Missing Values
    missing_indicators = ["", "NA", "N/A", "null", "-", "NULL", "None", "none", "NaN"]
    
    for col in df.columns:
        if df[col].dtype == 'object': 
            df[col] = df[col].replace(missing_indicators, np.nan)
    
    print("Missing value standardization completed")
    return df

def convert_boolean_columns(df):
    # Identify and convert boolean columns
    boolean_indicators = {
        'true': True, 'false': False,
        'yes': True, 'no': False, 
        '1': True, '0': False,
        'y': True, 'n': False,
        't': True, 'f': False
    }
    
    for col in df.columns:
        if df[col].dtype == 'object' and not df[col].isna().all():
            # Check if column contains boolean values
            unique_vals = df[col].dropna().astype(str).str.lower().unique()
            if all(str(v) in boolean_indicators for v in unique_vals if v):
                df[col] = df[col].astype(str).str.lower().map(boolean_indicators)
                print(f"Column '{col}' converted to boolean type")
    
    return df

def clean_data_types(df):
    # Clean and convert data types with explicit schema
    
    # First convert boolean columns
    df = convert_boolean_columns(df)
    
    # Identify and convert date columns to yyyy-MM-dd format
    date_columns = []
    for col in df.columns:
        col_lower = col.lower()
        if any(keyword in col_lower for keyword in ['date', 'time', 'day']):
            date_columns.append(col)
    
    for col in date_columns:
        try:
            # Ensure date format is yyyy-MM-dd
            df[col] = pd.to_datetime(df[col], errors='coerce')
            # Format back to string in yyyy-MM-dd format if needed
            # df[col] = df[col].dt.strftime('%Y-%m-%d')
            print(f"Column '{col}' has been converted to date type with yyyy-MM-dd format")
        except Exception as e:
            print(f"Error converting column '{col}' to date type: {e}")
    
    # Identify and convert numeric columns
    numeric_columns = []
    for col in df.columns:
        if any(keyword in col.lower() for keyword in ['price', 'volume', 'amount', 'close', 'open', 'high', 'low', 'return', 'value']):
            numeric_columns.append(col)
    
    for col in numeric_columns:
        if col in df.columns and df[col].dtype == 'object':
            try:
                df[col] = pd.to_numeric(df[col], errors='coerce')
                print(f"Column '{col}' has been converted to numeric type")
            except Exception as e:
                print(f"Error converting column '{col}' to numeric type: {e}")
    
    # Convert string columns to proper string type
    for col in df.columns:
        if df[col].dtype == 'object' and not pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].astype('string')
            print(f"Column '{col}' converted to string type")
    
    return df

def remove_duplicates(df):
    # Remove duplicate rows
    initial_count = len(df)
    df = df.drop_duplicates()
    final_count = len(df)
    print(f"Deduplication: Reduced from {initial_count} rows to {final_count} rows")
    return df

def main():
    print("Starting the data cleansing process...")
    
    # Load and verify data
    df = load_and_inspect_data()
    if df is None:
        return 
    # Standardized Column Names
    df = normalize_column_names(df) 
    # Trim all unwanted spaces
    df = trim_all_spaces(df)
    # Standardize Missing Values
    df = standardize_missing_values(df)
    # Cleaning Data Types with explicit schema
    df = clean_data_types(df)
    # Remove duplicate rows
    df = remove_duplicates(df)
    
    # Final data info
    print("\nFinal Data Information:")
    print(f"Shape: {df.shape}")
    print(f"Column Data Types:")
    print(df.dtypes)
    print(f"Null Value Statistics:")
    print(df.isnull().sum())
    
    output_dir = 'data/cleaned'
    os.makedirs(output_dir, exist_ok=True)
    # Save as Parquet file
    output_path = 'data/cleaned/cleaned.parquet'
    df.to_parquet(output_path, index=False)
    print(f"\nThe cleaned data has been saved to: {output_path}")
    
    return df

if __name__ == "__main__":
    df_cleaned = main()