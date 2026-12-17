"""Simple automated data-quality tests (the QA side of the project).
Run after cleaning: python src/data_quality_checks.py
"""
import pandas as pd

df = pd.read_csv("data/sales_clean.csv", parse_dates=["order_date"])
checks = {
    "order_id is unique": df["order_id"].is_unique,
    "no missing values": df.isna().sum().sum() == 0,
    "quantity is between 1 and 4": df["quantity"].between(1, 4).all(),
    "discount is between 0 and 100": df["discount_pct"].between(0, 100).all(),
    "revenue is positive": (df["revenue"] > 0).all(),
    "dates are inside 2024-2025": df["order_date"].between("2024-01-01", "2025-12-31").all(),
    "region values are standardised": set(df["region"]) == {"South", "North", "West", "East"},
    "revenue matches price x qty x discount": (
        (df["unit_price"] * df["quantity"] * (1 - df["discount_pct"] / 100) - df["revenue"]).abs() < 0.01
    ).all(),
}
failed = 0
for name, ok in checks.items():
    print(("PASS  " if ok else "FAIL  ") + name)
    failed += not ok
raise SystemExit(1 if failed else 0)
