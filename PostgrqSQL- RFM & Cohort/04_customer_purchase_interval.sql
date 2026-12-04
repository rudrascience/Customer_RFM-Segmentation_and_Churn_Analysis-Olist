-- Business Queries:
-- 1. How frequently do customers make repeat purchases?
-- 2. What is the average time between purchases?
-- 3. Which customers are purchasing less frequently?
-- 4. Which customers may be at risk of churn?
-- 5. How long does it take customers to make their second purchase?

WITH customer_purchase_history AS(
    SELECT c.customer_unique_id,
        o.order_id,
        o.order_purchase_timestamp,
        LAG(o.order_purchase_timestamp) OVER (PARTITION BY c.customer_unique_id
            ORDER BY o.order_purchase_timestamp) AS previous_purchase_date
    FROM orders o
    INNER JOIN customers c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
)
SELECT customer_unique_id,
    order_id,
    previous_purchase_date,
    order_purchase_timestamp AS current_purchase_date,
-- Purchase interval in days
    ROUND((EXTRACT(EPOCH FROM (
                    order_purchase_timestamp - previous_purchase_date)) / 86400
        )::NUMERIC, 2) AS purchase_interval_days,

-- Categorize purchase frequency
    CASE WHEN previous_purchase_date IS NULL
            THEN 'First Purchase'
        WHEN order_purchase_timestamp - previous_purchase_date <= INTERVAL '30 days'
            THEN 'Frequent Customer'
        WHEN order_purchase_timestamp - previous_purchase_date <= INTERVAL '90 days'
            THEN 'Regular Customer'
        WHEN order_purchase_timestamp - previous_purchase_date <= INTERVAL '180 days'
            THEN 'Occasional Customer'
        ELSE 'Infrequent Customer'
    END AS purchase_behavior
FROM customer_purchase_history
ORDER BY customer_unique_id,
    order_purchase_timestamp;

-- Result : Most of the purchases are of first time buyers.
