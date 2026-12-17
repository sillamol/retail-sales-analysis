"""Generate a realistic (synthetic) raw sales dataset with deliberate data-quality problems.

Why synthetic? It lets us practise the full workflow (clean -> SQL -> insights) with known
issues to fix. You can later swap in a real Kaggle retail dataset and reuse the same pipeline.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N_ORDERS = 6000
N_CUSTOMERS = 1800

CITY_REGION = {
    "Kochi": "South", "Bengaluru": "South", "Chennai": "South", "Hyderabad": "South",
    "Delhi": "North", "Mumbai": "West", "Pune": "West", "Kolkata": "East",
}
CITY_WEIGHTS = [0.08, 0.20, 0.12, 0.12, 0.18, 0.14, 0.10, 0.06]

PRODUCTS = {
    "Electronics": [("Wireless Earbuds", 2499), ("Smartwatch", 4999), ("Power Bank", 1299), ("Bluetooth Speaker", 1999)],
    "Home & Kitchen": [("Air Fryer", 5499), ("Mixer Grinder", 3299), ("Cookware Set", 2799), ("Water Bottle", 499)],
    "Fashion": [("Running Shoes", 2999), ("Backpack", 1499), ("Sunglasses", 999), ("T-Shirt", 599)],
    "Books & Stationery": [("Notebook Pack", 299), ("Programming Book", 899), ("Desk Organizer", 449), ("Gel Pen Set", 199)],
}
CATEGORY_WEIGHTS = [0.30, 0.25, 0.30, 0.15]

# Dates: festive season (Oct-Dec) is busier, Jan-Feb is quieter
days = pd.date_range("2024-01-01", "2025-12-31", freq="D")
day_w = np.ones(len(days))
day_w[days.month.isin([10, 11, 12])] *= 1.6
day_w[days.month.isin([1, 2])] *= 0.85
day_w[days.dayofweek >= 5] *= 1.15
day_w /= day_w.sum()
order_dates = np.sort(rng.choice(days, size=N_ORDERS, p=day_w))

# Customers: a few buy often, most buy once or twice
cust_w = rng.gamma(0.7, size=N_CUSTOMERS)
cust_w /= cust_w.sum()
customer_city = rng.choice(list(CITY_REGION), size=N_CUSTOMERS, p=CITY_WEIGHTS)
cust_idx = rng.choice(N_CUSTOMERS, size=N_ORDERS, p=cust_w)

categories = rng.choice(list(PRODUCTS), size=N_ORDERS, p=CATEGORY_WEIGHTS)
product_names, unit_prices = [], []
for cat in categories:
    name, price = PRODUCTS[cat][rng.integers(0, 4)]
    product_names.append(name)
    unit_prices.append(price)

festive = pd.DatetimeIndex(order_dates).month.isin([10, 11, 12])
discount = np.where(
    festive,
    rng.choice([0, 5, 10, 15, 20, 30], size=N_ORDERS, p=[0.15, 0.15, 0.20, 0.20, 0.20, 0.10]),
    rng.choice([0, 5, 10, 15, 20, 30], size=N_ORDERS, p=[0.40, 0.20, 0.20, 0.12, 0.06, 0.02]),
).astype(float)

df = pd.DataFrame({
    "order_id": [f"ORD-{i:06d}" for i in range(1, N_ORDERS + 1)],
    "order_date": pd.to_datetime(order_dates).strftime("%Y-%m-%d"),
    "customer_id": [f"CUST-{c + 1:04d}" for c in cust_idx],
    "city": customer_city[cust_idx],
    "channel": rng.choice(["Website", "Mobile App", "Marketplace"], size=N_ORDERS, p=[0.45, 0.40, 0.15]),
    "category": categories,
    "product": product_names,
    "unit_price": unit_prices,
    "quantity": rng.choice([1, 2, 3, 4], size=N_ORDERS, p=[0.60, 0.25, 0.10, 0.05]),
    "discount_pct": discount,
    "payment_method": rng.choice(["UPI", "Card", "COD", "Wallet"], size=N_ORDERS, p=[0.50, 0.30, 0.15, 0.05]),
})
df["region"] = df["city"].map(CITY_REGION)

# ---- Deliberately dirty the data (so we can practise cleaning) ----
n = len(df)
df.loc[rng.choice(n, int(n * 0.03), replace=False), "discount_pct"] = np.nan      # missing discounts
df.loc[rng.choice(n, int(n * 0.02), replace=False), "payment_method"] = np.nan     # missing payment method
case_idx = rng.choice(n, int(n * 0.08), replace=False)
df.loc[case_idx, "region"] = [r.lower() if i % 2 else r.upper() for i, r in enumerate(df.loc[case_idx, "region"])]
space_idx = rng.choice(n, int(n * 0.03), replace=False)
df.loc[space_idx, "city"] = df.loc[space_idx, "city"] + " "                        # trailing spaces
dupes = df.sample(90, random_state=1)
df = pd.concat([df, dupes], ignore_index=True).sample(frac=1, random_state=7).reset_index(drop=True)

df.to_csv("data/sales_raw.csv", index=False)
print(f"Wrote data/sales_raw.csv with {len(df)} rows")
