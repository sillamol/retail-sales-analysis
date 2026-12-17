-- name: kpis
SELECT COUNT(*) AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(revenue), 0) AS total_revenue,
       ROUND(AVG(revenue), 0) AS avg_order_value
FROM sales;

-- name: monthly_revenue
-- Month-over-month growth using the LAG window function
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           ROUND(SUM(revenue), 0) AS revenue,
           COUNT(*) AS orders
    FROM sales
    GROUP BY month
)
SELECT month, revenue, orders,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly
ORDER BY month;

-- name: category_share
SELECT category,
       ROUND(SUM(revenue), 0) AS revenue,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS share_pct
FROM sales
GROUP BY category
ORDER BY revenue DESC;

-- name: top_products_per_category
-- RANK() inside each category, keep the top 2
WITH product_rev AS (
    SELECT category, product, ROUND(SUM(revenue), 0) AS revenue,
           RANK() OVER (PARTITION BY category ORDER BY SUM(revenue) DESC) AS rnk
    FROM sales
    GROUP BY category, product
)
SELECT category, product, revenue, rnk
FROM product_rev
WHERE rnk <= 2
ORDER BY category, rnk;

-- name: region_performance
SELECT region,
       COUNT(*) AS orders,
       ROUND(SUM(revenue), 0) AS revenue,
       ROUND(AVG(revenue), 0) AS avg_order_value
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- name: discount_bands
SELECT CASE WHEN discount_pct = 0 THEN '0% (none)'
            WHEN discount_pct <= 10 THEN '5-10%'
            WHEN discount_pct <= 20 THEN '15-20%'
            ELSE '30%' END AS discount_band,
       COUNT(*) AS orders,
       ROUND(AVG(quantity), 2) AS avg_quantity,
       ROUND(AVG(revenue), 0) AS avg_order_value
FROM sales
GROUP BY discount_band
ORDER BY MIN(discount_pct);

-- name: repeat_customers
-- CTE: how much revenue comes from one-time vs repeat buyers?
WITH per_customer AS (
    SELECT customer_id, COUNT(*) AS orders, SUM(revenue) AS revenue
    FROM sales
    GROUP BY customer_id
)
SELECT CASE WHEN orders = 1 THEN 'One-time' ELSE 'Repeat (2+ orders)' END AS customer_type,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_customers,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS pct_of_revenue
FROM per_customer
GROUP BY customer_type;

-- name: channel_payment
SELECT channel, payment_method,
       COUNT(*) AS orders,
       ROUND(SUM(revenue), 0) AS revenue
FROM sales
GROUP BY channel, payment_method
ORDER BY revenue DESC
LIMIT 8;
