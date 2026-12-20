-- ============================================================
-- 02_analysis_queries.sql
-- Festive & Winter E-Commerce Revenue, Return & Retention Analyzer
-- All 9 analysis queries behind the dashboard, in one file.
--
-- Definitions
--   Gross sales   = sum of TotalPrice where IsCancelled = 0
--   Returns value = absolute sum of TotalPrice where IsCancelled = 1
--   Net revenue   = gross sales minus returns
--   Return rate   = returns value / gross sales
--   Festive       = November and December
-- Notes
--   Data runs from 2009-12-01 to 2011-12-09, so December 2011 is incomplete.
--   Retention queries use only rows with a customer ID and exclude returns.
-- Each query was exported to a CSV in data/results/ (file name in the heading).
-- ============================================================

USE winter_retail;


-- ------------------------------------------------------------
-- EXECUTIVE OVERVIEW
-- ------------------------------------------------------------

-- 1) e1_kpis.csv : headline numbers for the whole period
SELECT ROUND(SUM(CASE WHEN IsCancelled = 0 THEN TotalPrice END), 0)   AS gross_sales,
       ROUND(-SUM(CASE WHEN IsCancelled = 1 THEN TotalPrice END), 0)  AS returns_value,
       ROUND(SUM(TotalPrice), 0)                                      AS net_revenue,
       COUNT(DISTINCT CASE WHEN IsCancelled = 0 THEN Invoice END)     AS orders,
       COUNT(DISTINCT CustomerID)                                     AS customers,
       ROUND(SUM(CASE WHEN IsCancelled = 0 THEN TotalPrice END)
             / COUNT(DISTINCT CASE WHEN IsCancelled = 0 THEN Invoice END), 2) AS avg_order_value,
       ROUND(100 * -SUM(CASE WHEN IsCancelled = 1 THEN TotalPrice END)
             / SUM(CASE WHEN IsCancelled = 0 THEN TotalPrice END), 1) AS return_rate_pct
FROM sales;


-- 2) e2_monthly_trend.csv : monthly gross sales, returns, net revenue, return rate
SELECT YearMonth,
       ROUND(SUM(CASE WHEN IsCancelled = 0 THEN TotalPrice END), 0)   AS gross_sales,
       ROUND(-SUM(CASE WHEN IsCancelled = 1 THEN TotalPrice END), 0)  AS returns_value,
       ROUND(SUM(TotalPrice), 0)                                      AS net_revenue,
       ROUND(100 * -SUM(CASE WHEN IsCancelled = 1 THEN TotalPrice END)
             / SUM(CASE WHEN IsCancelled = 0 THEN TotalPrice END), 1) AS return_rate_pct
FROM sales
GROUP BY YearMonth
ORDER BY YearMonth;


-- 3) e3_festive_window.csv : same calendar window each year (1 Nov to 9 Dec)
--    so that the incomplete December 2011 is compared fairly.
--    2009 contains December only because the data starts on 1 Dec 2009.
SELECT Year,
       ROUND(SUM(CASE WHEN IsCancelled = 0 THEN TotalPrice END), 0) AS gross_sales
FROM sales
WHERE Month = 11 OR (Month = 12 AND DAY(InvoiceDate) <= 9)
GROUP BY Year
ORDER BY Year;


-- 4) e4_top_countries.csv : top 10 countries by net revenue
SELECT Country,
       ROUND(SUM(TotalPrice), 0)   AS net_revenue,
       COUNT(DISTINCT CustomerID)  AS customers
FROM sales
GROUP BY Country
ORDER BY net_revenue DESC
LIMIT 10;


-- ------------------------------------------------------------
-- PRODUCT & RETURNS
-- ------------------------------------------------------------

-- 5) p1_top_festive_products.csv : top 15 products by revenue in Nov-Dec
--    (December 2011 excluded because it is incomplete)
SELECT StockCode,
       Description,
       ROUND(SUM(TotalPrice), 0) AS festive_revenue,
       SUM(Quantity)             AS units
FROM sales
WHERE IsFestive = 1
  AND IsCancelled = 0
  AND YearMonth <> '2011-12'
GROUP BY StockCode, Description
ORDER BY festive_revenue DESC
LIMIT 15;


-- 6) p2_most_returned_products.csv : highest return rate among products
--    with at least 100 units sold (avoids noise from rarely sold items)
SELECT StockCode,
       Description,
       SUM(CASE WHEN IsCancelled = 0 THEN Quantity ELSE 0 END)   AS units_sold,
       -SUM(CASE WHEN IsCancelled = 1 THEN Quantity ELSE 0 END)  AS units_returned,
       ROUND(100 * -SUM(CASE WHEN IsCancelled = 1 THEN Quantity ELSE 0 END)
             / SUM(CASE WHEN IsCancelled = 0 THEN Quantity ELSE 0 END), 1) AS return_rate_pct
FROM sales
GROUP BY StockCode, Description
HAVING units_sold >= 100
ORDER BY return_rate_pct DESC
LIMIT 15;


-- ------------------------------------------------------------
-- CUSTOMER RETENTION
-- ------------------------------------------------------------

-- 7) r2_repeat_rate.csv : share of identified customers who ordered more than once
SELECT COUNT(*)                                       AS customers,
       SUM(orders >= 2)                               AS repeat_customers,
       ROUND(100 * SUM(orders >= 2) / COUNT(*), 1)    AS repeat_pct
FROM (
  SELECT CustomerID, COUNT(DISTINCT Invoice) AS orders
  FROM sales
  WHERE CustomerID IS NOT NULL
    AND IsCancelled = 0
  GROUP BY CustomerID
) t;


-- 8) r3_festive_customers_came_back.csv : of customers whose first purchase was
--    in Nov-Dec 2010, how many bought again between Jan and Mar 2011?
WITH first_purchase AS (
  SELECT CustomerID, MIN(InvoiceDate) AS first_date
  FROM sales
  WHERE CustomerID IS NOT NULL
    AND IsCancelled = 0
  GROUP BY CustomerID
),
new_festive AS (
  SELECT CustomerID
  FROM first_purchase
  WHERE first_date >= '2010-11-01' AND first_date < '2011-01-01'
)
SELECT COUNT(*)                                   AS new_festive_customers,
       SUM(came_back)                             AS came_back_jan_mar,
       ROUND(100 * SUM(came_back) / COUNT(*), 1)  AS came_back_pct
FROM (
  SELECT n.CustomerID,
         EXISTS (
           SELECT 1
           FROM sales s
           WHERE s.CustomerID = n.CustomerID
             AND s.IsCancelled = 0
             AND s.InvoiceDate >= '2011-01-01'
             AND s.InvoiceDate <  '2011-04-01'
         ) AS came_back
  FROM new_festive n
) t;


-- ------------------------------------------------------------
-- BUSINESS INSIGHTS
-- ------------------------------------------------------------

-- 9) i1_customer_concentration.csv : share of revenue from the top 10% of customers
WITH customer_revenue AS (
  SELECT CustomerID, SUM(TotalPrice) AS revenue
  FROM sales
  WHERE CustomerID IS NOT NULL
  GROUP BY CustomerID
),
ranked AS (
  SELECT revenue,
         NTILE(10) OVER (ORDER BY revenue DESC) AS decile
  FROM customer_revenue
)
SELECT ROUND(100 * SUM(CASE WHEN decile = 1 THEN revenue END) / SUM(revenue), 1)
       AS top10pct_revenue_share
FROM ranked;
