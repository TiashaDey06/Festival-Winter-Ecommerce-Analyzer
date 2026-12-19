# PHASE 1: DIAGNOSIS (Read-Only Checks)
# Purpose: Inspect the data without deleting

import pandas as pd
# Read all sheets from the Excel file into a dictionary of DataFrames
sheet_2009_2010 = pd.read_excel(r"D:\Data Analytics\SQL Project\Festival-Winter-Ecommerce-Analyzer\data\raw\online_retail_II.xlsx", sheet_name="Year 2009-2010")
sheet_2010_2011 = pd.read_excel(r"D:\Data Analytics\SQL Project\Festival-Winter-Ecommerce-Analyzer\data\raw\online_retail_II.xlsx", sheet_name="Year 2010-2011")

# Check total number of rows and columns in both sheets
print("Shape of sheet_2009_2010: ", sheet_2009_2010.shape)
print("Shape of sheet_2010_2011: ", sheet_2010_2011.shape)

# Combine both sheets into one DataFrame
df = pd.concat([sheet_2009_2010, sheet_2010_2011], ignore_index=True)
print("Shape of the merged sheet: ", df.shape)

#Remove duplicates and update df
print("Duplicate rows found: ", df.duplicated().sum())
df = df.drop_duplicates()
print("New Shape after removing duplicates:", df.shape)

# Check missing values 
print("Missing Customer ID: ", df["Customer ID"].isnull().sum())
print("Missing Description: ", df["Description"].isnull().sum())
print("Missing Price:", df["Price"].isnull().sum())
print("Missing InvoiceDate:", df["InvoiceDate"].isnull().sum())

# Check current data types
print("Before:\n", df.dtypes[["Price","InvoiceDate"]])

# Convert Price to decimal (float) and InvoiceDate to datetime
df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

# Verify the updated datatypes
print("\nAfter:\n", df.dtypes[["Price","InvoiceDate"]])

# Check negative or zero quantities
print("Zero or negative quantity rows: ", (df["Quantity"]<=0).sum())

# Convert Invoice column to text so we can check its first character
df["Invoice"] = df["Invoice"].astype(str)

# Find all rows where Invoice starts with 'C'
cancellations = df[df["Invoice"].str.startswith("C")]

# Find Total Cancellation rows 
print("Total Cancellation rows: ",len(cancellations))

# Find non-cancellation rows where Quantity is <= 0
non_cancel_neg = df[(~df["Invoice"].str.startswith("C")) & (df["Quantity"] <= 0)]
print("Normal invoices with zero/negative Quantity:", len(non_cancel_neg))

# Check rows where Price is <= 0, BUT Quantity is positive (> 0)
free_items = df[(df["Price"] <= 0) & (df["Quantity"] > 0)]
print("Positive quantity with zero/negative price:", len(free_items))

# Ensure StockCode is text
df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()

# Find StockCodes that do NOT contain any digits (likely service/fee codes)
odd = (df[~df["StockCode"].str.match(r"^\d{5}")].groupby("StockCode")
         .agg(rows=("Invoice","size"), max_price=("Price","max"), example=("Description","first"))
         .sort_values("max_price", ascending=False))
print(odd.to_string())



# PHASE 2: CLEANING & ACTION (Modifying df)
# Purpose: Apply rules and save the final file

# Flag cancellations (returns)
df["IsCancelled"] = df["Invoice"].astype(str).str.startswith("C")

# Flag rows with missing Customer ID (guest checkouts)
df["HasCustomerID"] = df["Customer ID"].notnull()

# Drop rows with Price <= 0 (free items, write-offs, bad debt)
df = df[df["Price"] > 0].copy()

# Drop any remaining non-cancellation rows where Quantity <= 0
df = df[(df["IsCancelled"]) | (df["Quantity"] > 0)].copy()

# Check the final results
print("Cleaned shape:", df.shape)
print("Cancellation rows kept:", df["IsCancelled"].sum())
print("Rows missing Customer ID kept:", (~df["HasCustomerID"]).sum())

# List the non-product service/fee codes you identified in Cell 2
service_codes = ["POST", "D", "DOT", "M", "BANK CHARGES", "CRUK", "S", "AMAZONFEE", "B", "ADJUST", "ADJUST2", "C2", "TEST001", "TEST002"]

# Save the row count before filtering so we can measure the impact
rows_before = len(df)

# Keep only rows whose StockCode is NOT in service_codes
df = df[~df["StockCode"].isin(service_codes)].copy()

# Print how many rows were removed and the new shape
print("Service rows removed:", rows_before - len(df))
print("New shape:", df.shape)

# Clean text and IDs
df = df.rename(columns={"Customer ID": "CustomerID"})
df["CustomerID"] = df["CustomerID"].astype("Int64")
df["Description"] = df["Description"].fillna("UNKNOWN").astype(str).str.strip().str.upper()
df["Country"] = df["Country"].astype(str).str.strip()

# Quick check of the updated data types and a few rows
print(df[["CustomerID", "StockCode", "Description", "Country"]].dtypes)
print(df[["CustomerID", "StockCode", "Description", "Country"]].head(5))

# Add analysis columns
df["Year"] = df["InvoiceDate"].dt.year
df["Month"] = df["InvoiceDate"].dt.month
df["YearMonth"]  = df["InvoiceDate"].dt.strftime("%Y-%m")
df["TotalPrice"] = (df["Quantity"] * df["Price"]).round(2)
df["IsFestive"] = df["Month"].isin([11, 12])

# Quick preview of the new columns
print(df[["InvoiceDate", "Year", "Month", "Quantity", "Price", "TotalPrice"]].head(5))

# Final sanity checks and export
print(df.shape)
print(df.isna().sum())
pd.options.display.float_format = "{:,.2f}".format
print(df[["Quantity", "Price", "TotalPrice"]].describe())

# convert flags to 0/1 for MySQL (do this last; earlier lines use IsCancelled as True/False)
for c in ["IsCancelled", "HasCustomerID", "IsFestive"]:
    df[c] = df[c].astype(int)

# last checks (all should print 0)
print((df["IsCancelled"].eq(1) & (df["Quantity"] > 0)).sum(), "cancellations with positive qty")
print(df["InvoiceDate"].isna().sum(), "missing dates")
print(df.duplicated().sum(), "duplicates")

import os
OUT_DIR = r"D:/Data Analytics/SQL Project/Festival-Winter-Ecommerce-Analyzer/data/proccessed"
os.makedirs(OUT_DIR, exist_ok=True)
df.to_csv(os.path.join(OUT_DIR, "cleaned_retail.csv"), index=False)
print("saved:", df.shape)