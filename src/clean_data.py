"""Clean the raw sales file, log every fix, and load the result into SQLite."""
import sqlite3
import pandas as pd

raw = pd.read_csv("data/sales_raw.csv")
log = [f"Raw rows: {len(raw)}"]

df = raw.copy()

# 1. Remove exact duplicate orders
before = len(df)
df = df.drop_duplicates(subset="order_id", keep="first")
log.append(f"Removed {before - len(df)} duplicate orders (same order_id)")

# 2. Standardise text columns
df["city"] = df["city"].str.strip()
fixed_region = (df["region"] != df["region"].str.title()).sum()
df["region"] = df["region"].str.strip().str.title()
log.append(f"Standardised casing on {fixed_region} region values; stripped spaces from city")

# 3. Handle missing values (assumptions documented in README)
missing_disc = df["discount_pct"].isna().sum()
df["discount_pct"] = df["discount_pct"].fillna(0)
missing_pay = df["payment_method"].isna().sum()
df["payment_method"] = df["payment_method"].fillna("Unknown")
log.append(f"Filled {missing_disc} missing discounts with 0 and {missing_pay} missing payment methods with 'Unknown'")

# 4. Correct data types and add the revenue column
df["order_date"] = pd.to_datetime(df["order_date"])
df["revenue"] = (df["unit_price"] * df["quantity"] * (1 - df["discount_pct"] / 100)).round(2)
df = df.sort_values("order_date").reset_index(drop=True)
log.append(f"Clean rows: {len(df)}")

df.to_csv("data/sales_clean.csv", index=False)
with sqlite3.connect("data/sales.db") as conn:
    out = df.copy()
    out["order_date"] = out["order_date"].dt.strftime("%Y-%m-%d")
    out.to_sql("sales", conn, if_exists="replace", index=False)

print("\n".join(log))
