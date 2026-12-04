-- Business Queries:
-- 1. Do on-time deliveries receive higher average review scores?
-- 2. What percentage of late-delivery orders receive negative reviews?
-- 3. How much does customer satisfaction differ between delivery categories?
-- 4. Is delivery performance a potential customer churn indicator?

WITH delivery_performance AS(
    SELECT o.order_id,
        o.order_purchase_timestamp,
        o.order_delivered_customer_date,
        o.order_estimated_delivery_date,
        CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date
            THEN 'On-Time Delivery'
            WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'Late Delivery'
            ELSE 'Not Categorised'
        END AS delivery_status,
        CASE WHEN o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
            THEN EXTRACT(DAY FROM (
                    o.order_delivered_customer_date - o.order_estimated_delivery_date)
            ) END AS delivery_delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'),
review_analysis AS(
    SELECT dp.delivery_status,
        COUNT(DISTINCT dp.order_id) AS total_orders,
        COUNT(r.review_id) AS total_reviews,
        ROUND(AVG(r.review_score)::NUMERIC,2)AS average_review_score,
        COUNT(r.review_id) FILTER (
            WHERE r.review_score = 5)AS five_star_reviews,
        COUNT(r.review_id) FILTER (
            WHERE r.review_score <= 2)AS negative_reviews,
        ROUND(AVG(dp.delivery_delay_days)::NUMERIC,2) AS average_delay_days
    FROM delivery_performance dp
    LEFT JOIN reviews r
        ON dp.order_id = r.order_id
    GROUP BY dp.delivery_status)
SELECT delivery_status,
    total_orders,
    total_reviews,
    average_review_score,
    five_star_reviews,
    negative_reviews,
    average_delay_days,
    ROUND(five_star_reviews * 100.0 / NULLIF(total_reviews, 0),2
	)AS five_star_review_percentage,
    ROUND(negative_reviews * 100.0 / NULLIF(total_reviews, 0),2
    ) AS negative_review_percentage
FROM review_analysis
ORDER BY average_review_score DESC;

-- Results:
-- On-time deliveries received higher average review scores of 4.29
-- 54.03 % of late-delivery orders received negative reviews
-- On-time delivery satisfied more customers as more customers gave 5-star rating who received to on-time delivery
-- Negetive review percentage for on-time delivery 9.23 % whereas for late deliveries the same is 54.03 %
		-- Thus it can be implied that customer churn reduces due to on-time delivery
