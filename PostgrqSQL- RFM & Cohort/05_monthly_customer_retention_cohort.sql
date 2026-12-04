-- Business Query:
-- Monthly COHORT RETENTION calculation.

WITH customer_monthly_activity AS (
-- 1: Identify unique customer purchases by month
    SELECT DISTINCT
        c.customer_unique_id,
        DATE_TRUNC('month', o.order_purchase_timestamp)::DATE AS order_month
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp IS NOT NULL
),
customer_cohort AS (

-- 2: Identify each customer's first purchase month
    SELECT customer_unique_id, order_month,
        MIN(order_month) OVER (PARTITION BY customer_unique_id
        ) AS cohort_month
    FROM customer_monthly_activity),
cohort_index AS(

-- 3: Calculate months since first purchase
    SELECT customer_unique_id,
        cohort_month,
        order_month,
        (EXTRACT(YEAR FROM AGE(order_month, cohort_month)) * 12
            +
         EXTRACT(MONTH FROM AGE(order_month, cohort_month))
        )::INT AS month_number
    FROM customer_cohort
),
cohort_size AS(

-- 4: Calculate original cohort size
    SELECT cohort_month,
        COUNT(DISTINCT customer_unique_id) AS cohort_customers
    FROM cohort_index
    GROUP BY cohort_month
),
retention AS (

-- 5: Calculate retained customers
    SELECT cohort_month,
        month_number,
        COUNT(DISTINCT customer_unique_id) AS retained_customers
    FROM cohort_index
    GROUP BY cohort_month,
        month_number
)
-- 6: Calculate monthly retention percentage
SELECT
    r.cohort_month,
    cs.cohort_customers,
    r.month_number,
    r.retained_customers,
    ROUND(r.retained_customers * 100.0 /
        NULLIF(cs.cohort_customers, 0), 2) AS retention_percentage
FROM retention r
JOIN cohort_size cs
    ON r.cohort_month = cs.cohort_month
ORDER BY
    r.cohort_month,
    r.month_number;
