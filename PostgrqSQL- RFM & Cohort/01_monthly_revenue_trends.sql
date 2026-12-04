-- BUSINESS QUESTIONS

-- Monthly Revenue Trends: (using DATE_TRUNC)
-- Business Questions Answered:
-- 1. How much product revenue was generated each month?
-- 2. How many delivered orders occurred?
-- 3. How many unique customers purchased?
-- 4. How much shipping revenue was recorded?
-- 5. What was the average item price?
-- 6. How did the previous month perform?
-- 7. Is revenue growing or declining?

-- FORMULA : [{(Total Revenue - Previous Month Revenue)/(revious_month_revenue)} * 100 ]

WITH monthly_revenue As(
	SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp)AS revenue_month,
		COUNT(DISTINCT o.order_id)AS total_orders,
		COUNT(DISTINCT c.customer_unique_id)AS total_customers,
		SUM(oi.price)AS total_revenue,
		SUM(oi.freight_value)AS total_freight,
		SUM(oi.price + oi.freight_value)AS revenue_including_freight,
		AVG(oi.price)as avg_product_price
	FROM orders o
	INNER JOIN customers c
        ON o.customer_id = c.customer_id
	INNER JOIN order_items oi
        ON o.order_id = oi.order_id
	WHERE o.order_status = 'delivered'
	GROUP BY
        DATE_TRUNC('month', o.order_purchase_timestamp)),
revenue_analysis AS(
	SELECT
        revenue_month,
        total_orders,
        total_customers,
        total_revenue,
        total_freight,
        revenue_including_freight,
        avg_product_price,

        LAG(total_revenue) OVER(ORDER BY revenue_month)AS previous_month_revenue
	FROM monthly_revenue)
SELECT
    TO_CHAR(revenue_month, 'YYYY-MM')AS month,
	total_orders,
	total_customers,
	ROUND(total_revenue::NUMERIC, 2)AS monthly_revenue,
	ROUND(total_freight::NUMERIC, 2)AS freight_revenue,
	ROUNd(revenue_including_freight::NUMERIC, 2)As revenue_including_freight,
	ROUND(avg_product_price::NUMERIC, 2)AS avg_product_price,
	ROUND(previous_month_revenue::NUMERIC,2)AS previous_month_revenue,
	ROUND((
          (total_revenue - previous_month_revenue)
           / NULLIF(previous_month_revenue, 0)) * 100, 2)AS revenue_growth_percentage
FROM revenue_analysis
ORDER BY revenue_month;
