# Stock Market Analysis Project

## Project Overview
A complete stock market data analysis project featuring data cleaning, aggregation analysis, and interactive visualization.

## Installation and Setup

### Prerequisites
- Python 3.8+
- UV package manager

### Install Dependencies
```
uv sync
```

## Usage

### 1. Data Cleaning
```
uv run python src/data_cleaning.py
```

- Loads CSV from GitHub
- Normalizes column names to snake_case
- Handles missing values and standardizes data types
- Removes duplicates
- Saves as cleaned.parquet

### 2. Aggregation Analysis
```
uv run python src/aggregations.py
```

Creates three aggregations:
- **agg1.parquet**: Daily average closing price by ticker
- **agg2.parquet**: Average trading volume by sector
- **agg3.parquet**: Simple daily return by ticker

### 3. Streamlit Visualization
```
uv run streamlit run src/streamlit_app.py
```

- Interactive filters (date range, ticker selection)
- Multiple chart types (line, bar, box plots)
- Real-time data filtering

## Features

### Data Cleaning
- Column name normalization
- Missing value standardization
- Data type conversion
- Duplicate removal
- Output to Parquet format

### Aggregation Analysis
1. Daily average closing price by ticker
2. Average trading volume by sector
3. Simple daily return by ticker

### Visualization
- Interactive date range filtering
- Multi-select ticker filtering
- Line charts for price trends
- Bar charts for volume analysis
- Box plots for returns distribution

## Data Source
Raw data from: https://raw.githubusercontent.com/gchandra10/filestorage/main/stock_market.csv

## Technology Stack
- Python
- Pandas
- Streamlit
- Plotly
- PyArrow

## Screenshots
See `/screenshots` folder for Streamlit application output images.