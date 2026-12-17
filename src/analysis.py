"""Run every SQL query in sql/queries.sql, print the results and save charts."""
import re
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

conn = sqlite3.connect("data/sales.db")
text = open("sql/queries.sql").read()
queries = {m[0]: m[1] for m in re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name:|\Z)", text, flags=re.S)}
results = {name: pd.read_sql(sql, conn) for name, sql in queries.items()}

pd.set_option("display.width", 160)
for name, res in results.items():
    print(f"\n=== {name} ===")
    print(res.to_string(index=False))

BLUE, ORANGE = "#2563eb", "#f97316"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})

# 1. Monthly revenue trend
m = results["monthly_revenue"]
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(m["month"], m["revenue"] / 1e5, color=BLUE, marker="o")
ax.set_title("Monthly revenue (₹ lakh) shows a clear Oct-Dec festive peak")
ax.set_ylabel("Revenue (₹ lakh)")
ax.set_xticks(range(0, len(m), 2))
ax.set_xticklabels(m["month"][::2], rotation=45)
fig.tight_layout(); fig.savefig("charts/monthly_revenue.png", dpi=150); plt.close(fig)

# 2. Category share
c = results["category_share"]
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(c["category"][::-1], c["share_pct"][::-1], color=BLUE)
for i, v in enumerate(c["share_pct"][::-1]):
    ax.text(v + 0.5, i, f"{v}%", va="center")
ax.set_title("Share of total revenue by category"); ax.set_xlabel("% of revenue")
fig.tight_layout(); fig.savefig("charts/category_share.png", dpi=150); plt.close(fig)

# 3. Region revenue
r = results["region_performance"]
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(r["region"], r["revenue"] / 1e5, color=BLUE)
ax.set_title("Revenue by region (₹ lakh)"); ax.set_ylabel("Revenue (₹ lakh)")
fig.tight_layout(); fig.savefig("charts/region_revenue.png", dpi=150); plt.close(fig)

# 4. Discounts vs basket size
d = results["discount_bands"]
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(d["discount_band"], d["avg_quantity"], color=ORANGE)
ax.set_title("Average units per order by discount band"); ax.set_ylabel("Avg quantity")
fig.tight_layout(); fig.savefig("charts/discount_vs_quantity.png", dpi=150); plt.close(fig)
print("\nCharts saved to charts/")
