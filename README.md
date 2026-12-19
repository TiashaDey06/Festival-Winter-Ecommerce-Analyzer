# Festival & Winter E-commerce Revenue, Returns and Retention Analyzer

## Project Overview
An end-to-end data analytics project that explores seasonal sales patterns, product performance, return and cancellation activity, and customer retention for an online gift shop.

The goal is to help a small retail business make better decisions during festive and winter shopping seasons using historical transaction data.

## Business Questions
- How do sales change during the festive and winter shopping seasons?
- Which products and categories generate the most revenue?
- Which products experience higher cancellation or return activity?
- Do customers acquired during the festive season make repeat purchases?
- How do seasonal sales compare across different years?

## Tools & Technologies
- Python (Pandas, NumPy)
- SQL (MySQL)
- Data Visualization
- Streamlit
- AWS S3

## Dataset
UCI Online Retail II Dataset.

The original dataset is stored locally and is not included in this public repository.

## Project Progress

### Stage 1: Data Cleaning & Preparation — Completed
- Loaded and merged both worksheets from the UCI Online Retail II dataset.
- Identified and removed exact duplicate records.
- Investigated missing values and retained records with missing Customer IDs.
- Converted relevant columns to appropriate data types.
- Investigated cancellations, unusual quantities, prices and non-product service records.
- Created additional analytical columns, including Year, Month, YearMonth and TotalPrice.
- Exported the prepared dataset as a CSV file.

**Output:** Cleaned dataset containing approximately 1.02 million transaction records and 15 columns.
