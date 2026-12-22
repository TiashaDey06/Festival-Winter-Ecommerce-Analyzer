# 🎄 Festive & Winter E-Commerce Revenue, Return & Retention Analyzer

A solo data analytics project built during **AWS Winter Hacks (17–20 December 2026)**. It analyses 1.07 million real online-retail transactions to help a small gift shop decide what to stock, which products to fix and which customers to win back in the festive season.

🔗 **Live dashboard:** https://festival-winter-ecommerce-analyzer.streamlit.app/

(If the app is asleep, click 'Yes, get this app back up!' and wait about a minute.)

## Problem and audience

Small online shops earn most of their revenue in the festive season, but their owners rarely know:

1. How much sales rise in November and December, and which products drive it.
2. Which products come back as returns or cancellations.
3. Whether customers won in the festive season buy again afterwards.

**Who it's for:** the owner or manager of a small online gift shop planning the next festive season.

## Dashboard

| Page | Contents |
|---|---|
| **Executive Overview** | KPIs, monthly sales with festive months highlighted, festive-window comparison, top countries |
| **Product & Returns** | Top festive products, highest return rates, return rate by month |
| **Customer Retention** | Repeat-customer rate and win-back of new November–December 2010 customers in January–March 2011 |
| **Insights & Recommendations** | Plain-language findings and four actions for the shop owner |

Filters: years for the monthly trend and the number of top products shown.

| Key metric | Value |
|---|---|
| Gross sales | £19,645,618 |
| Returns value | £716,532 |
| Net revenue | £18,929,086 |
| Orders | 39,516 |
| Identified customers | 5,875 |
| Average order value | £497.16 |
| Return rate | 3.6% |

## Architecture

```
Raw Excel (2 sheets, 1.07M rows)
   │  Python + pandas: merge, clean, flag returns, add features
   ▼
Cleaned CSV (1,021,350 rows × 15 columns)
   │  MySQL 8: load + 9 business queries
   ▼
9 result CSVs (data/results/)
   ▼
Streamlit dashboard, deployed from this repo on Streamlit Community Cloud
```

**Tech stack:** Python (pandas, NumPy), MySQL 8, Plotly, Streamlit, Git and GitHub.

## Data cleaning (`src/data_cleaning.py`)

- Merged the two worksheets (1,067,371 rows) and removed 34,335 exact duplicates.
- Removed rows with a price of 0 or below (free items, write-offs, bad-debt adjustments).
- Removed 5,667 non-product service rows (postage, fees, manual and bank adjustments, test items).
- Kept cancellations (invoices starting with "C", 19,104 rows identified) and flagged them as returns.
- Kept rows without a customer ID for revenue and flagged them so retention can exclude them.
- Added `Year`, `Month`, `YearMonth`, `TotalPrice`, `IsCancelled`, `HasCustomerID` and `IsFestive`.
- **Result:** 1,021,350 rows × 15 columns.

## AWS

I registered through AWS Builder Center, completed student verification and created an AWS account. I could not sign in to the AWS console during the event, so this version runs on MySQL and Streamlit Community Cloud rather than AWS services.

**Where AWS fits next:** Amazon S3 for the 110 MB cleaned dataset (too large for GitHub), Amazon Athena or RDS for the SQL layer, AWS Lambda for scheduled data refreshes, and AWS App Runner or Amplify for hosting the dashboard.

## Repository structure

```
├── app.py                  Streamlit dashboard
├── .streamlit/config.toml  Christmas theme
├── data/results/           9 query result CSVs used by the dashboard
├── sql/                    01_create_database_and_load.sql, 02_analysis_queries.sql
├── src/data_cleaning.py    Cleaning and preparation script
└── requirements.txt
```

The raw dataset and the 110 MB cleaned file are not stored in this repository.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

To rebuild from scratch: download the dataset (link below), run `src/data_cleaning.py`, load the output with `sql/01_create_database_and_load.sql`, run `sql/02_analysis_queries.sql` and save each result into `data/results/` using the file names in the SQL comments.

## Limitations

- The data ends on 9 December 2011, so December 2011 is incomplete. The festive-window comparison uses the same 1 November to 9 December window each year, and 2009 contains December only.
- Rows without a customer ID count towards revenue but are excluded from retention.
- Many customers are wholesalers, so a few very large orders affect averages.
- All amounts are in British pounds.

## Hackathon compliance

- **Built during the event:** all analysis, SQL, dashboard and deployment work was done between 17 and 20 December 2026. Earlier I only learned the tools.
- **Solo entry:** designed, built, deployed and documented by one participant.
- **AWS:** registered through AWS Builder Center and created an AWS account; console access was unavailable during the event, so no AWS service is used (see the AWS section).
- **Open-source libraries:** pandas, NumPy, Plotly, Streamlit, SQLAlchemy, PyMySQL.
- **AI tools used:** Claude (Anthropic) for guidance, code review, debugging and documentation. I ran and checked all code and results myself.

## Dataset credit

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. Licensed under CC BY 4.0.

## Author

Tiasha Dey, Computer Science Engineering student and aspiring data analyst
