CREATE DATABASE ecommerce_analytics;
CREATE SCHEMA olist;

-- 1. creating tables
-- Table: "customers"

CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix INT,
    customer_city VARCHAR(100),
    customer_state VARCHAR(10)
);

-- Table: "orders"
CREATE TABLE orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    order_status VARCHAR(30),
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
);
-- Table "order_items"
CREATE TABLE order_items (
    order_id VARCHAR(50),
    order_item_id INT,
    product_id VARCHAR(50),
    seller_id VARCHAR(50),
    shipping_limit_date TIMESTAMP,
    price NUMERIC(12,2),
    freight_value NUMERIC(12,2),

    PRIMARY KEY(order_id, order_item_id)
);

-- Table: "payments"
CREATE TABLE payments (
    order_id VARCHAR(50),
    payment_sequential INT,
    payment_type VARCHAR(50),
    payment_installments INT,
    payment_value NUMERIC(12,2),

    PRIMARY KEY(order_id, payment_sequential)
);

-- Table: "reviews"
CREATE TABLE reviews (
    review_id VARCHAR(50),
    order_id VARCHAR(50),
    review_score INT,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);

-- Table: "products"
CREATE TABLE products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_category_name VARCHAR(150),
    product_name_length INT,
    product_description_length INT,
    product_photos_qty INT,
    product_weight_g INT,
    product_length_cm INT,
    product_height_cm INT,
    product_width_cm INT
);

-- Table: "sellers"
CREATE TABLE sellers (
    seller_id VARCHAR(50) PRIMARY KEY,
    seller_zip_code_prefix INT,
    seller_city VARCHAR(100),
    seller_state VARCHAR(10)
);

-- Table: "category_translation"
CREATE TABLE category_translation (
    product_category_name VARCHAR(150) PRIMARY KEY,
    product_category_name_english VARCHAR(150)
);

-- 2. DATA LOADING
COPY customers FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_customers_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY orders FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_orders_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY order_items FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_order_items_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY payments FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_order_payments_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY reviews FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_order_reviews_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY products FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_products_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY sellers FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\olist_sellers_dataset.csv' DELIMITER ',' CSV HEADER ;
COPY category_translation FROM 'D:\Kaggle\E-Commmerce customer Intelligence Retention\Datasets\product_category_name_translation.csv' DELIMITER ',' CSV HEADER ;


-- 3. DATA VALIDATION
SELECT COUNT(*) FROM customers
UNION ALL 
SELECT COUNT(*) FROM orders
UNION ALL 
SELECT COUNT(*) FROM order_items
UNION ALL
SELECT COUNT(*) FROM payments
UNION ALL
SELECT COUNT(*) FROM reviews;

-- Check: Duplicate customer records

SELECT customer_unique_id,
	COUNT(*) AS total_records
FROM customers
GROUP BY customer_unique_id
HAVING COUNT(*) > 1;

-- Check: Missing Values

SELECT COUNT(*) AS total_orders,
COUNT(*) FILTER(
	WHERE order_delivered_customer_date IS NULL
)AS missing_delivery_date,
COUNT(*) FILTER(
	WHERE order_purchase_timestamp IS NULL
)AS missing_purchase_date
FROM orders;

-- Check: Order Status distribution

SELECT order_status,
	COUNT(*)AS total_orders,
	ROUND(
		COUNT(*) * 100.0/ SUM(COUNT(*)) OVER(),2
	)AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- Identify Invalid Transactions

SELECT * FROM order_items
WHERE price < 0 OR freight_value < 0 ;

-- Find orders that have no trace in 'customers' table

SELECT o.order_id FROM orders o
LEFT JOIN customers c
ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL ;

-- 4. Create the Customer Revenue Analytical View:
-- An order can have multiple items and multiple payment records, joining them directly can multiply revenue.
-- Thus, to consider their different grains - aggregating each independently.

CREATE OR REPLACE VIEW customer_order_metrics
AS
WITH item_revenue AS(
	SELECT order_id,
		SUM(price) AS product_revenue,
		SUM(freight_value)AS freight_revenue
	FROM order_items
	GROUP BY order_id
),	payment_revenue AS(
	SELECT order_id, SUM(payment_value) AS payment_revenue
	FROM payments
	GROUP BY order_id
)
SELECT
	c.customer_unique_id,
	c.customer_city,
	c.customer_state,

	o.order_id,
	o.order_status,
	o.order_purchase_timestamp,

	i.product_revenue,
	i.freight_revenue,

	p.payment_revenue

FROM orders o
JOIN customers c 
	ON o.customer_id = c.customer_id
LEFT JOIN item_revenue i
	ON o.order_id = i.order_id
LEFT JOIN payment_revenue p
	ON o.order_id = p.order_id;


-- 5. RFM Customer Segmentation:

-- For RFM, we will use product revenue as main monetary metric.
-- R : Recency = Days Since the customer's last purchase
-- F : Number of completed purchase
-- M : Total product revenue generated

-- Creation of customer-level RFM table
-- using delivery orders as the primary completed-purchase population

CREATE OR REPLACE VIEW customer_rfm AS
WITH customer_metrics AS(
	SELECT customer_unique_id,
		MAX(order_purchase_timestamp) AS last_purchase_date,
		COUNT(DISTINCT order_id) AS frequency,
		SUM(product_revenue)AS monetary,
		MAX(customer_state)AS customer_state
FROM customer_order_metrics
WHERE order_status = 'delivered'
GROUP BY customer_unique_id
),
reference_date AS(
	SELECT MAX(order_purchase_timestamp) + INTERVAL '1 day' AS analysis_date
	FROM orders
)
SELECT c.customer_unique_id,
	c.customer_state,
	c.last_purchase_date,
	r.analysis_date,
	EXTRACT(DAY FROM (r.analysis_date - c.last_purchase_date))AS recency,
	c.frequency,
	ROUND(c.monetary::NUMERIC, 2)AS monetary
FROM customer_metrics c
CROSS JOIN reference_date r;

-- Here the view uses dataset's maximum purchase date as its reference date.

-- Calculation of RFM Score:

CREATE OR REPLACE VIEW customer_rfm_scores AS
SELECT *,
	NTILE(5) OVER( ORDER BY recency DESC)AS r_score,
	NTILE(5) OVER(ORDER BY frequency ASC)As f_score,
	NTILE(5) OVER(ORDER BY monetary ASC)AS m_score
FROM customer_rfm;

-- Lower recency, highre frequency, higher monetary value should receive higher scores

-- Creating Customer Segments:
CREATE OR REPLACE VIEW customer_segments AS
SELECT *,
	CASE WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4
			THEN 'Champions'
		WHEN r_score >= 3 AND f_score >= 4
			THEN 'Loyal Customers'
		WHEN r_score <= 2 AND f_score >= 3
			THEN 'At Risk'
		WHEN r_score >= 4 AND f_score <= 2
			THEN 'New Customers'
		WHEN r_score >= 3 AND f_score <= 2
			THEN 'Potential Loyalists'
		WHEN r_score <= 2 AND f_score <= 2 
			THEN 'Lost Customers'
		ELSE 'Others'
	END AS customer_segment
FROM customer_rfm_scores;

-- Segment Performance

SELECT customer_segment,
	COUNT(*)AS customers,
	ROUND(avg(monetary),2)AS avg_customer_value,
	ROUND(AVG(frequency),2)AS avg_frequency,
	ROUND(AVG(recency),2)AS avg_recency,
	ROUND(sum(monetary),2)AS total_revenue
FROM customer_segments
GROUP BY customer_segment
ORDER BY total_revenue DESC;

-- Revenue Contribution

SELECT customer_segment,
	SUM(monetary)As revenue,
	ROUND(SUm(monetary)*100.0 / SUM(SUM(monetary)) OVER(),2
	)AS revenue_percentage
FROM customer_segments
GROUP BY customer_segment
ORDER BY revenue DESC;

-- Identify TOP 10% customers

WITH ranked_customers AS (
SELECT *,
	percent_rank() OVER( ORDER BY monetary DESC)AS revenue_percentile
FROM customer_segments
)
SELECT * FROM ranked_customers
WHERE revenue_percentile <= 0.10
ORDER BY monetary DESC;

