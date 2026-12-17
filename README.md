# Retail Sales Analysis: SQL + Python

An end-to-end data analysis of 6,000 online orders (2024–2025) for a fictional Indian e-commerce store.
The project covers the full analyst workflow: **clean messy data → automated quality checks → SQL analysis → charts → business recommendations.**

> **About the data:** The dataset is synthetic. I generated it with `src/generate_data.py` and deliberately added
> real-world problems (duplicates, missing values, inconsistent text) so I could practise cleaning. The patterns in it
> (e.g. the festive peak) were built in, so treat the numbers as a demonstration of method, not real market findings.
> The same pipeline works on any real sales dataset with similar columns.

## Business questions
1. How is revenue trending, and is there seasonality?
2. Which categories, products and regions drive revenue?
3. Do discounts actually make customers buy more?
4. How much revenue depends on repeat customers?

## Key findings
| # | Finding | Evidence |
|---|---------|----------|
| 1 | **Festive season (Oct–Dec) is the peak.** In 2024 it brought ~59% more orders per month than Jan–Sep, but only ~39% more revenue. | 352 vs 222 orders/month; ₹9.7 lakh vs ₹6.9 lakh revenue/month |
| 2 | **Two categories earn ~74% of revenue.** Electronics (37.5%) and Home & Kitchen (36.7%). Books & Stationery is only 3.3%. | Category share query |
| 3 | **A few hero products dominate.** Smartwatch and Air Fryer are the top earners in their categories (₹33.0 lakh and ₹30.7 lakh). | `top_products_per_category` |
| 4 | **South India generates 51% of revenue** (₹93.7 lakh of ₹183 lakh). East is the smallest region (5%). | Region query |
| 5 | **Discounts do not increase basket size.** Average units per order stays ~1.6 at every discount level, while average order value drops from ₹3,289 (no discount) to ₹2,075 (30% off). | Discount bands query |
| 6 | **Repeat customers drive revenue.** 75% of customers order more than once and account for 95% of revenue. | Repeat customers query |

Total: 6,000 orders, 1,279 customers, ₹1.83 crore revenue, average order value ₹3,050.

## Recommendations
- **Stock up and plan ahead for Oct–Dec**, since order volume jumps by more than half.
- **Rethink deep discounts.** They cut order value without making people buy more units. Test smaller discounts or bundle offers instead.
- **Invest in retention.** Repeat buyers are the core of revenue, so loyalty offers and reminders are worth testing.
- **Grow the East region and the Books category** or decide deliberately not to, since both are small.

## Charts
![Monthly revenue](charts/monthly_revenue.png)
![Category share](charts/category_share.png)
![Region revenue](charts/region_revenue.png)
![Discount vs quantity](charts/discount_vs_quantity.png)

## Project structure
```
retail-sales-analysis/
├── data/
│   ├── sales_raw.csv          # messy input (6,090 rows)
│   ├── sales_clean.csv        # cleaned output (6,000 rows)
│   └── sales.db               # SQLite database used by the SQL queries
├── sql/queries.sql            # 8 analysis queries (CTEs, window functions)
├── src/
│   ├── generate_data.py       # creates the synthetic raw data
│   ├── clean_data.py          # cleans data and logs every fix
│   ├── data_quality_checks.py # 8 automated QA checks
│   └── analysis.py            # runs the SQL and draws the charts
└── charts/
```

## How to run
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/clean_data.py
python src/data_quality_checks.py   # all checks should PASS
python src/analysis.py
```

## Data cleaning steps
| Problem found | Rows | Fix |
|---|---|---|
| Duplicate orders (same order_id) | 90 | Removed |
| Region text in mixed case (`south`, `SOUTH`) | 480 | Standardised to Title Case |
| City names with trailing spaces | ~180 | Stripped |
| Missing discount | 180 | Assumed 0% (no discount recorded) |
| Missing payment method | 120 | Labelled "Unknown" |

## Skills demonstrated
- **SQL:** aggregations, CTEs, window functions (`LAG`, `RANK`, `SUM() OVER`), `CASE`, date functions
- **Python:** pandas data cleaning, matplotlib charts, sqlite3
- **Data quality / QA:** automated validation checks with pass/fail output
- **Analytics thinking:** turning numbers into business recommendations

## Next steps
- Rebuild the dashboard in **Power BI** or **Tableau** using `data/sales_clean.csv`
- Repeat the analysis on a real dataset from Kaggle
