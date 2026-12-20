-- ============================================================
-- 01_create_database_and_load.sql
-- Festive & Winter E-Commerce Revenue, Return & Retention Analyzer
-- Creates the database and table, loads the cleaned CSV, adds indexes.
-- Tested on MySQL 8+.
-- ============================================================

-- 1. Database
CREATE DATABASE IF NOT EXISTS winter_retail;
USE winter_retail;

-- 2. Table (one row per invoice line, produced by src/data_cleaning.py)
DROP TABLE IF EXISTS sales;
CREATE TABLE sales (
  Invoice        VARCHAR(20)   NOT NULL,   -- starts with 'C' for cancellations (returns)
  StockCode      VARCHAR(20)   NOT NULL,
  Description    VARCHAR(255),
  Quantity       INT           NOT NULL,   -- negative for returns
  InvoiceDate    DATETIME      NOT NULL,
  Price          DECIMAL(10,3) NOT NULL,   -- unit price in GBP
  CustomerID     INT           NULL,       -- NULL for guest / unrecorded customers
  Country        VARCHAR(60),
  IsCancelled    TINYINT(1),               -- 1 = return
  HasCustomerID  TINYINT(1),
  Year           SMALLINT,
  Month          TINYINT,
  YearMonth      CHAR(7),                  -- 'YYYY-MM'
  TotalPrice     DECIMAL(12,2),            -- Quantity x Price (negative for returns)
  IsFestive      TINYINT(1)                -- 1 = November or December
);

-- 3. Load the cleaned CSV
-- The CSV must be inside the folder returned by:
--   SHOW VARIABLES LIKE 'secure_file_priv';
-- Change the path below to match your machine (use forward slashes).
LOAD DATA INFILE 'D:/path/to/your/secure_file_priv_folder/retail_clean.csv'
INTO TABLE sales
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
  Invoice,
  StockCode,
  Description,
  Quantity,
  InvoiceDate,
  Price,
  @CustomerID,
  Country,
  IsCancelled,
  HasCustomerID,
  Year,
  Month,
  YearMonth,
  TotalPrice,
  IsFestive
)
SET CustomerID = NULLIF(@CustomerID, '');

-- 4. Verify the load
-- Expected: 1,021,350 rows, 227,167 rows without a customer ID,
-- dates from 2009-12-01 to 2011-12-09.
SELECT COUNT(*)                    AS total_rows,
       SUM(CustomerID IS NULL)     AS rows_without_customer,
       MIN(InvoiceDate)            AS first_date,
       MAX(InvoiceDate)            AS last_date
FROM sales;

-- 5. Indexes for faster analysis
CREATE INDEX idx_cust  ON sales(CustomerID);
CREATE INDEX idx_ym    ON sales(YearMonth);
CREATE INDEX idx_stock ON sales(StockCode);
