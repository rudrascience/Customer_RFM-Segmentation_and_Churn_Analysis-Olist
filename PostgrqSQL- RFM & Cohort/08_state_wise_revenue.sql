-- Business Queries:
-- Which Brazilian states contribute the most revenue?
-- Where the customer base is concentrated?
-- Which geographical markets offer opportunities for business expansion?

SELECT c.customer_state AS state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT c.customer_unique_id) AS total_customers,
    ROUND(SUM(oi.price)::NUMERIC, 2) AS total_revenue,
    ROUND(AVG(oi.price)::NUMERIC, 2) AS avg_product_value,
    ROUND(SUM(oi.freight_value)::NUMERIC, 2) AS total_freight,
    ROUND(SUM(oi.price) * 100.0 / SUM(SUM(oi.price)) OVER (),2) AS revenue_contribution_percentage
FROM orders o
INNER JOIN customers c
    ON o.customer_id = c.customer_id
INNER JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

-- Results:
-- Brazilian State 'SP' contributes for most of the revenue of = 5067633.16
-- Customer base is concentrated mostly in states SP, RJ, MG (39156, 11917, 11001 respectively)
-- States such as RR, AP, AC have least concentration, orders, revenue thus these states are open for market expansion
