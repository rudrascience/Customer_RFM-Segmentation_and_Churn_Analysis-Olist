-- CUSTOMER COHORT ANALYSIS

WITH customer_first_purchase AS(

-- 1: Identify each customer's first purchase month

	SELECT c.customer_unique_id,
	MIN(o.order_purchase_timestamp) AS first_purchase_date,
		DATE_TRUNC('month',MIN(o.order_purchase_timestamp)
        )AS cohort_month
	FROM orders o
    JOIN customers c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id),
customer_activity AS (

-- 2: Identify each customer's monthly activity
	
	SELECT DISTINCT c.customer_unique_id,
        DATE_TRUNC('month',o.order_purchase_timestamp
        )AS purchase_month
    FROM orders o
    JOIN customers c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'),
cohort_data AS(

-- 3: Combine cohort and monthly activity
	
	SELECT f.customer_unique_id,
        f.cohort_month,
        a.purchase_month,
        (EXTRACT(YEAR FROM a.purchase_month) - EXTRACT(YEAR FROM f.cohort_month)
        ) * 12 + (EXTRACT(MONTH FROM a.purchase_month)- EXTRACT(MONTH FROM f.cohort_month)
        ) AS cohort_index
    FROM customer_first_purchase f
    JOIN customer_activity a
        ON f.customer_unique_id = a.customer_unique_id
    WHERE a.purchase_month >= f.cohort_month),
cohort_size AS (

-- 4: Calculate initial cohort size
	
	SELECT cohort_month,COUNT(DISTINCT customer_unique_id)AS total_customers
    FROM customer_first_purchase
    GROUP BY cohort_month),
cohort_retention AS(

-- 5: Calculate retained customers
    
	SELECT cohort_month, cohort_index,
        COUNT(DISTINCT customer_unique_id)AS active_customers
    FROM cohort_data
    GROUP BY cohort_month,cohort_index),
final_cohort AS (

-- 6: Calculate retention percentage

    SELECT r.cohort_month, r.cohort_index,
			r.active_customers,s.total_customers,
			ROUND(r.active_customers * 100.0 / NULLIF(s.total_customers, 0),2
			)AS retention_percentage,
			ROUND((
                s.total_customers - r.active_customers) * 100.0/ NULLIF(s.total_customers, 0),2
				)AS churn_percentage

    FROM cohort_retention r
    JOIN cohort_size s

        ON r.cohort_month = s.cohort_month

)

-- 7: Final output with cohort ranking

SELECT TO_CHAR(cohort_month, 'YYYY-MM')AS cohort_month,
    cohort_index,
    active_customers,
    total_customers,
    retention_percentage,
    churn_percentage,
    RANK() OVER (PARTITION BY cohort_month
        ORDER BY retention_percentage DESC)AS retention_rank
FROM final_cohort
ORDER BY
    cohort_month,
    cohort_index;
