-- Business Queries:
-- 1.Total distinct customers who placed delivered orders
-- 2.Customers with more than one delivered order
-- 3.Customers with exactly one delivered order
-- 4.Percentage of customers who purchased more than once
-- 5.Percentage of customers who purchased only once


-- Formula : [ Repeat Purchase Rate = {(Repeat Customers)/(Total Customers)} * 100 ]

WITH customer_orders AS(
	SELECT c.customer_unique_id,
		COUNT(DISTINCT o.order_id) As total_orders
	FROM orders o
	INNER JOIN customers c
		ON o.customer_id = c.customer_id
	WHERE o.order_status = 'delivered'
	GROUP BY c.customer_unique_id
),
customer_classification As(
	SELECT customer_unique_id, total_orders,
		CASE WHEN total_orders > 1 THEN 'Repeat Customer'
			ELSE 'One-Time Customer'
		END AS customer_type
	FROM customer_orders
)
SELECT COUNT(*) total_customers,
	COUNT(*) FILTER(
			WHERE customer_type = 'Repeat Customer')AS repeat_customers,
	COUNT(*) FILTER(
			WHERE customer_type = 'One-Time Customer')AS one_time_customers,
	Round(COUNT(*) FILTER(
			WHERE customer_type = 'Repeat Customer') * 100.0 / NULLIF(COUNT(*),0),
			2)AS repeat_purchase_rate_percentage,
	Round(COUNT(*) FILTER(
			WHERE customer_type = 'One-Time Customer') * 100.0 / NULLIF(COUNT(*),0),
			2)AS one_time_purchase_rate_percentage
FROM customer_classification;


-- Result : 
-- 1.Total distinct customers who placed delivered orders = 93358
-- 2.Customers with more than one delivered order = 2801
-- 3.Customers with exactly one delivered order = 90557
-- 4.Percentage of customers who purchased more than once = 3 %
-- 5.Percentage of customers who purchased only once = 97 %

-- Thus, we can conclude that more number of customers purchased only one time than repeated customers.
