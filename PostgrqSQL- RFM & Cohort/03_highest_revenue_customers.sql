-- Business Task:
-- Identify the highest-revenue customers 
-- Helps the marketing team prioritize VIP benefits, loyalty programs and customer retention campaigns.

WITH customer_revenue AS(
	SELECT  c.customer_unique_id,
			c.customer_city,
			c.customer_state,
			COUNT(DISTINCT o.order_id)AS total_orders,
			ROUND(SUM(oi.price)::NUMERIC, 2)AS total_revenue
	FROM customers c
	INNER JOIN orders o
		ON c.customer_id = o.customer_id
	INNER JOIN order_items oi
		ON o.order_id = oi.order_id
	WHERE o.order_status = 'delivered'
	GROUP BY c.customer_unique_id,
			c.customer_city,
			c.customer_state
),
ranked_customers AS(
	SELECT *, RANK() OVER(ORDER BY total_revenue DESC)AS revenue_rank
	FROM customer_revenue
)
SELECT revenue_rank, customer_unique_id,
		customer_city, customer_state,
		total_orders, total_revenue
FROM ranked_customers
WHERE revenue_rank <= 10
ORDER BY revenue_rank;

-- Result:
-- Rio de janeiro has more revenue of 13440.00 than any other city
