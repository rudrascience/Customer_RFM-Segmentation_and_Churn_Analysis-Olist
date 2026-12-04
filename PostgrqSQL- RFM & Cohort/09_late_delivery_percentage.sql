-- Business Queries:
-- What is thenumber of total delivered orders?
-- How many delivered orders were on-time and how many were late?
-- What percent of orders were delivered late?

SELECT COUNT(order_id) AS total_delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
            THEN 1
            ELSE 0
        END)AS late_delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date <= order_estimated_delivery_date
            THEN 1
            ELSE 0
        END)AS on_time_delivered_orders,
    ROUND(100.0 * SUM(CASE
                WHEN order_delivered_customer_date > order_estimated_delivery_date
                THEN 1
                ELSE 0
            END) / NULLIF(COUNT(order_id), 0),2)AS late_delivery_percentage
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_estimated_delivery_date IS NOT NULL;

-- Results:
-- 96470 orders were delivered.
-- Among all orders 88644 were delivered on-time and 7826 were delivered late.
-- 8.11 % of all delivered orders were late.
