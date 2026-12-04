-- Business Query:
-- 1. Which product category generates the highest revenue?
-- 2. Which category sells the most items?
-- 3. Which category attracts the most unique customers?
-- 4. Which category has the highest average item price?
-- 5. Which categories contribute the most to overall revenue?

SELECT COALESCE(ct.product_category_name_english,
        p.product_category_name,'Unknown')AS product_category,
    COUNT(DISTINCT o.order_id)AS total_orders,
    COUNT(DISTINCT c.customer_unique_id)AS unique_customers,
    COUNT(oi.order_item_id)AS total_items_sold,
    
	ROUND(SUM(oi.price)::NUMERIC, 2)AS total_revenue,
    ROUND(SUM(oi.freight_value)::NUMERIC, 2)AS total_freight,
    ROUND(SUM(oi.price)::NUMERIC / NULLIF(COUNT(oi.order_item_id), 0),2)AS avg_item_price,
    ROUND(SUM(oi.price)::NUMERIC / NULLIF(COUNT(DISTINCT o.order_id), 0),2)AS revenue_per_order,
    ROUND(SUM(oi.price) * 100.0 / NULLIF(SUM(SUM(oi.price)) OVER(),0),2
    )AS revenue_contribution_pct
FROM orders o
INNER JOIN customers c
    ON o.customer_id = c.customer_id
INNER JOIN order_items oi
    ON o.order_id = oi.order_id
INNER JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY COALESCE(ct.product_category_name_english,
        p.product_category_name,'Unknown')
ORDER BY total_revenue DESC;

-- Results:
-- 1. Health Beauty product category generates the highest revenue = 1233131.72
-- 2. Bad Bath Table product category sold most items numbered at 10953
-- 3. Bad Bath Table product category attracts most unique customers of 9008
-- 4. Computers have highest average item price of 1098.92
-- 5. Health Beauty product category contributes the most to overall revenue = 9.33 %
