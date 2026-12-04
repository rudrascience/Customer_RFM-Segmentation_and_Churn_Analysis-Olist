-- Payment Method Contribution:

-- Business Queries:
-- 1. Which payment method contributes the highest percentage of total payment revenue?
-- 2. Which payment method has the highest average transaction value?
-- 3. Which payment method is used for the highest number of orders?
-- 4. Is the most frequently used payment method also the highest revenue contributor?
-- 5. Which payment methods should the company prioritize when optimizing its checkout experience?

WITH payment_analysis AS(SELECT payment_type,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(*) AS total_transactions,
        SUM(payment_value) AS total_payment,
        AVG(payment_value) AS avg_payment,
        MIN(payment_value) AS min_payment,
        MAX(payment_value) AS max_payment
    FROM payments
    GROUP BY payment_type)
SELECT payment_type,
    total_orders,
    total_transactions,
    ROUND(total_payment::NUMERIC, 2) AS total_payment,
    ROUND(avg_payment::NUMERIC, 2) AS avg_payment,
    ROUND(min_payment::NUMERIC, 2) AS min_payment,
    ROUND(max_payment::NUMERIC, 2) AS max_payment,
    ROUND(total_payment * 100.0 / NULLIF(SUM(total_payment) OVER (), 0),2
    )AS revenue_contribution_percentage,
    RANK() OVER(ORDER BY total_payment DESC)AS payment_method_rank
FROM payment_analysis
ORDER BY total_payment DESC;

-- Results:
-- Credit Card contributes for the highest 78.34 % contribution in the total revenue.
-- Credit Card has the highest avg. transaction value of 163.32
-- Credit card used for highest number of orders = 76505
-- Most frequently credit card is being used for transaction which also contributes for highest revenue.
-- Thus, Company should prioritize credit card to optimize its checkout experience.
