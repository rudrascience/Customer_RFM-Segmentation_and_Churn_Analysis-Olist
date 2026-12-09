# Olist Customer Intelligence: RFM Segmentation & Churn Analysis

### Turning E-Commerce Transaction Data into Customer Retention Strategies Through SQL, Python, Machine Learning & Business Analytics

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Scikit Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-EC6B23?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)

---

## Project Overview

Customer acquisition is expensive. Retaining existing customers and understanding their purchasing behavior are critical to sustainable e-commerce growth.

This project analyzes the Brazilian E-Commerce Public Dataset by Olist to uncover customer purchasing patterns, identify high-value customer segments, measure customer retention, and investigate potential customer churn.

The project combines **PostgreSQL, Python, statistical analysis, machine learning, and interactive visualization** to transform raw transactional data into actionable business insights.

Rather than focusing exclusively on predictive modeling, this project follows an end-to-end customer analytics approach:

- Customer behavior analysis.
- RFM-based customer segmentation.
- Cohort-based retention analysis.
- Customer inactivity and churn analysis.
- Machine learning experimentation.
- Interactive Customer360 dashboard.
- Data-driven customer retention recommendations.

The ultimate objective is to help e-commerce businesses understand their customers, identify retention opportunities, and make better customer relationship management decisions.

---

## Executive Business Summary

The analysis reveals a significant customer retention challenge within the Olist marketplace.

Out of **93,358 customers with delivered orders, only 2,801 customers made repeat purchases.**

This represents a repeat purchase rate of approximately **3.00%**.

### Key Business Metrics

| Business Metric | Result |
|---|---:|
| Total Orders Analyzed | 99,441 |
| Unique Customer IDs | 96,096 |
| Customers with Delivered Orders | 93,358 |
| Repeat Customers | 2,801 |
| One-Time Customers | 90,557 |
| Repeat Purchase Rate | 3.00% |
| One-Time Purchase Rate | 97.00% |
| Average Monthly Cohort Retention | 0.76% |
| Average Product Revenue per Order | R$137.75 |
| Average Freight Revenue per Order | R$22.82 |

### Key Business Finding

**Approximately 97% of delivered-order customers made only one purchase.**

This highlights a substantial opportunity to improve customer retention and encourage second purchases.

From a business perspective, even a relatively small improvement in repeat purchasing could create meaningful opportunities for revenue growth and customer lifetime value improvement.

*Note: These figures are based on the project's historical analytical extract. Revenue averages are calculated using available non-null observations.*

---

## Business Problem

E-commerce businesses generate large amounts of transactional data, but raw transaction records alone do not explain customer behavior.

The business needs answers to several important questions:

1. Who are the most valuable customers?
2. Which customers purchase frequently?
3. Which customers have not purchased recently?
4. What percentage of customers return after their first purchase?
5. How does customer retention change over time?
6. Which customer segments should receive retention campaigns?
7. Can historical purchasing behavior help identify customers at risk of becoming inactive?

This project addresses these questions using customer analytics, RFM segmentation, cohort analysis, and exploratory churn modeling.

---

## Dataset Description

**Dataset:** Brazilian E-Commerce Public Dataset by Olist.

**Source:** Kaggle – Brazilian E-Commerce Public Dataset by Olist.

The dataset contains historical transactional information from an online marketplace operating in Brazil.

It includes information about:

- Customers.
- Orders.
- Order items.
- Payments.
- Products.
- Product categories.
- Reviews.
- Sellers.
- Geographical locations.
- Delivery information.

### Dataset Coverage

| Attribute | Description |
|---|---|
| Marketplace | Olist Brazilian E-Commerce |
| Country | Brazil |
| Transaction Period | September 2016 – October 2018 |
| Orders | 99,441 |
| Unique Customers | 96,096 |
| Primary Analytical Unit | Customer / Order |
| Business Focus | Customer Retention and Churn |

### Important Dataset Tables

| Dataset | Business Purpose |
|---|---|
| Customers | Customer identification and geographical information |
| Orders | Purchase dates, order status, and delivery information |
| Order Items | Product prices, freight, and order-level revenue |
| Payments | Payment amounts and payment methods |
| Products | Product attributes and categories |
| Reviews | Customer satisfaction and review scores |

The project combines transactional and customer-level information to create analytical datasets suitable for customer behavior analysis.

---

# Analytical Approach

The project is divided into six major analytical workstreams.

1. SQL-Based Data Analysis
2. Exploratory Data Analysis
3. RFM Customer Segmentation
4. Cohort Retention Analysis
5. Customer Churn Analysis and Machine Learning
6. Interactive Customer360 Dashboard

---

## 1. SQL-Based Data Analysis – PostgreSQL

PostgreSQL is used to prepare and analyze transactional data and generate customer-level business metrics.

The SQL analysis focuses on extracting meaningful business insights from raw e-commerce transactions.

### Key SQL Analysis

- Data preparation and table creation.
- Customer-level aggregation.
- Monthly revenue analysis.
- Customer purchase frequency.
- Repeat customer identification.
- RFM metric calculation.
- Customer churn-related analysis.
- Cohort retention analysis.
- Customer purchasing behavior.

### Business Questions Addressed

- How does revenue change over time?
- How many customers make repeat purchases?
- Which customers contribute the most revenue?
- How frequently do customers purchase?
- Which customers have become inactive?
- How does retention vary across acquisition cohorts?

**Business Value:** SQL provides a scalable foundation for transforming raw transactional data into customer-level analytical datasets.

---

## 2. Exploratory Data Analysis (EDA)

Exploratory Data Analysis is performed using Python to understand customer purchasing patterns and identify potential business opportunities.

### Key Areas of Investigation

**Customer Analysis**
- Unique customer distribution.
- Purchase frequency.
- One-time versus repeat customers.
- Customer geographical distribution.

**Revenue Analysis**
- Product revenue.
- Freight revenue.
- Revenue distribution.
- Average order-level revenue.

**Order Analysis**
- Order status distribution.
- Purchase trends over time.
- Order frequency.
- Delivery-related metrics.

**Customer Experience**
- Review scores.
- Delivery performance.
- Customer satisfaction patterns.

### Key Finding

The analysis identifies 90,557 one-time customers among 93,358 customers with delivered orders.

This indicates that customer acquisition is not translating into repeat purchasing at a high rate.

---

## 3. RFM Customer Segmentation

RFM analysis is used to understand customer value based on historical purchasing behavior.

RFM stands for:

| Metric | Definition | Business Interpretation |
|---|---|---|
| Recency (R) | Days since the customer's last purchase | How recently did the customer purchase? |
| Frequency (F) | Number of delivered orders | How frequently does the customer purchase? |
| Monetary (M) | Total product revenue | How much revenue has the customer generated? |

### RFM Calculation

**Recency**

Number of days between the customer's most recent delivered purchase and the analysis reference date.

**Frequency**

Total number of distinct delivered orders associated with a customer.

**Monetary**

Total product revenue generated by the customer through delivered orders.

### RFM Scoring

Each customer receives an R, F, and M score between 1 and 5.

Quantile-based scoring is used to divide customers according to their purchasing behavior.

The resulting scores help distinguish valuable customers from customers who may require additional engagement.

### Customer Segmentation Strategy

The project implements the following rule-based customer segments:

| Customer Segment | RFM Condition | Business Interpretation |
|---|---|---|
| Champions | R ≥ 4, F ≥ 4, M ≥ 4 | Recent, frequent, high-value customers |
| Loyal Customers | R ≥ 3, F ≥ 4 | Customers with strong purchasing frequency |
| New Customers | R ≥ 4, F ≤ 2 | Recently acquired customers |
| Potential Loyalists | R ≥ 3, F ≤ 2 | Customers with potential to become loyal |
| At Risk | R ≤ 2, F ≥ 3 | Previously frequent customers who have not purchased recently |
| Lost Customers | R ≤ 2, F ≤ 2 | Customers with low recency and frequency scores |
| Others | Remaining combinations | Customers outside the defined segments |

### Business Recommendations by Segment

| Segment | Recommended Strategy |
|---|---|
| Champions | VIP rewards, exclusive offers, loyalty benefits |
| Loyal Customers | Membership programs and personalized recommendations |
| New Customers | Welcome campaigns and second-purchase incentives |
| Potential Loyalists | Cross-selling and personalized promotions |
| At Risk | Targeted reactivation campaigns |
| Lost Customers | Win-back campaigns and discount experiments |

**Business Value:** RFM segmentation helps businesses move beyond generic marketing campaigns and develop customer-specific engagement strategies.

*Note: These are rule-based segments using quantile-derived scores, not clusters generated by an unsupervised learning algorithm.*

---

## 4. Cohort Retention Analysis

Cohort analysis measures how customer purchasing behavior evolves over time.

Customers are grouped according to the month of their first purchase.

Each cohort is then tracked across subsequent months to understand repeat purchasing behavior.

### Analytical Methodology

1. Identify each customer's first purchase month.
2. Assign customers to acquisition cohorts.
3. Calculate subsequent monthly purchasing activity.
4. Measure customer retention relative to the original cohort.
5. Generate a cohort retention matrix.
6. Visualize retention patterns using a heatmap.

### Key Metric

| Metric | Result |
|---|---:|
| Average Monthly Cohort Retention | 0.76% |

### Business Interpretation

The analysis indicates relatively weak repeat purchasing activity.

This creates an opportunity to investigate:

- First-to-second purchase conversion.
- Customer onboarding effectiveness.
- Product replenishment behavior.
- Customer engagement campaigns.
- Long-term customer loyalty.

### Why Cohort Analysis Matters

Unlike aggregate monthly sales analysis, cohort analysis allows businesses to understand whether newly acquired customers continue purchasing after their initial transaction.

It helps distinguish between customer acquisition growth and actual customer retention.

---

## 5. Customer Churn Analysis & Machine Learning

Customer churn analysis investigates whether historical purchasing behavior can help identify customers who may become inactive.

The project develops an exploratory churn classification workflow using historical customer transaction data.

### Churn Definition

The notebook implements a forward-looking churn label using two time windows:

| Parameter | Definition |
|---|---|
| Observation Window | Previous 180 days |
| Prediction Horizon | Following 180 days |
| Churn = 1 | No purchase during the following 180 days |
| Churn = 0 | At least one purchase during the following 180 days |

Only customers with at least one purchase before the snapshot date are eligible.

### Feature Engineering

The model uses behavioral and transactional features to describe customer purchasing patterns.

| Feature | Description |
|---|---|
| Recency | Days since the last purchase |
| Frequency | Number of customer orders |
| Monetary | Total historical product revenue |
| Average Order Value | Average revenue per order |
| Customer Tenure | Time since the first purchase |
| Purchase Interval | Average days between purchases |
| Recent Frequency | Purchase activity during recent periods |
| Purchasing Trend | Changes in purchasing frequency |

### Machine Learning Models

Three classification algorithms are explored:

1. Logistic Regression
2. Random Forest
3. XGBoost

### Model Evaluation

The models are evaluated using:

- ROC-AUC
- Precision-Recall AUC
- Classification metrics

### Experimental Model Results

| Model | ROC-AUC | PR-AUC |
|---|---:|---:|
| Logistic Regression | 0.5069 | 0.9818 |
| Random Forest | 0.4853 | 0.9836 |
| XGBoost | 0.4892 | 0.9835 |

### Critical Model Evaluation Finding

The results indicate that the current experimental models do not demonstrate reliable discrimination between churn outcomes.

ROC-AUC values are close to 0.50, which is approximately random-ranking performance.

Furthermore, the test dataset has an extremely imbalanced target distribution, with approximately 98.8% positive churn observations.

This means the high PR-AUC values must be interpreted against the positive-class prevalence rather than treated as evidence of strong predictive performance.

### Model Improvement Opportunities

The following improvements are important before considering deployment:

- Revalidate churn-label generation.
- Ensure the future prediction window is fully observable.
- Use chronological train, validation, and test splits.
- Check for customer-level and temporal data leakage.
- Establish majority-class and prevalence baselines.
- Investigate class imbalance.
- Optimize classification thresholds.
- Evaluate precision and recall at business-relevant thresholds.
- Validate model performance on a genuinely future holdout dataset.

The notebook also includes an Optuna-based hyperparameter optimization workflow with 50 trials.

**Current status:** Exploratory machine learning implementation. The available results do not establish production-ready churn prediction performance.

---

## 6. Interactive Customer360 Dashboard – Streamlit

The project includes an interactive Streamlit application designed to make customer analytics accessible through a business-facing interface.

The application combines customer segmentation, inactivity analysis, revenue metrics, and customer exploration.

### Dashboard Modules

| Module | Functionality |
|---|---|
| Executive Overview | High-level customer and business KPIs |
| RFM Segmentation | Customer segment analysis |
| Churn / Inactivity Risk | Identify customers with extended inactivity |
| Customer Explorer | Explore individual customer records |
| Delivery & Reviews | Analyze delivery and customer experience |
| Data Quality | Inspect dataset completeness and quality |

### Key Dashboard Features

- Interactive customer filtering.
- State-level filtering.
- RFM segment exploration.
- Recency-based inactivity filtering.
- Customer-level metrics.
- Revenue analysis.
- Customer priority lists.
- Downloadable retention campaign lists.
- Delivery and review analysis.

### Inactivity Risk Identification

The dashboard uses a default inactivity threshold of 180 days.

Customers exceeding this threshold can be identified for potential reactivation campaigns.

**Important:** This dashboard indicator is based on historical recency. It is not a trained churn prediction probability.

### Running the Dashboard

```bash
streamlit run app.py
```

Upload the required Olist CSV files through the application interface.

---

# Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Database | PostgreSQL |
| Data Manipulation | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn, XGBoost |
| Model Explainability | SHAP |
| Hyperparameter Optimization | Optuna |
| Imbalanced Data Processing | imbalanced-learn |
| Interactive Dashboard | Streamlit |
| Database Connectivity | SQLAlchemy, psycopg2 |
| Model Persistence | Joblib |
| Development Environment | Jupyter Notebook |

---

# Repository Structure

```text
Customer_RFM-Segmentation_and_Churn_Analysis-Olist/
│
├── PostgrqSQL- RFM & Cohort/
│   └── SQL scripts for customer analytics,
│       RFM segmentation and cohort analysis
│
├── RFM_Cohort_Model_evaluation.ipynb
│   └── Exploratory analysis, RFM,
│       cohort retention and churn modeling
│
├── app.py
│   └── Streamlit Customer360 dashboard
│
├── .devcontainer/
│   └── Development environment configuration
│
├── .gitignore
│
├── LICENSE
│
└── readme.md
```

---

# Installation & Execution

## 1. Clone the Repository

```bash
git clone https://github.com/rudrascience/Customer_RFM-Segmentation_and_Churn_Analysis-Olist.git

cd Customer_RFM-Segmentation_and_Churn_Analysis-Olist
```

## 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

## 3. Install Dependencies

For the Streamlit application:

```bash
pip install streamlit pandas numpy plotly
```

For the complete analytical environment:

```bash
pip install matplotlib seaborn sqlalchemy psycopg2-binary scikit-learn xgboost shap imbalanced-learn joblib optuna
```

## 4. Configure PostgreSQL

Install PostgreSQL and configure your database connection before executing database-dependent notebook cells.

Avoid storing database credentials directly in source code or committing them to GitHub.

## 5. Run the Jupyter Notebook

Open:

```text
RFM_Cohort_Model_evaluation.ipynb
```

Execute the notebook cells after configuring the required dataset paths and database connection details.

## 6. Launch the Streamlit Dashboard

```bash
streamlit run app.py
```

Upload the required CSV files through the dashboard interface.

### Required CSV Files

```text
olist_customers_dataset.csv
olist_orders_dataset.csv
olist_order_items_dataset.csv
```

### Optional CSV Files

```text
olist_order_reviews_dataset.csv
olist_products_dataset.csv
product_category_name_translation.csv
olist_order_payments_dataset.csv
```

Optional datasets enable additional analytical functionality.

---

# Business Recommendations & Strategic Insights

The analysis identifies several opportunities for improving customer retention.

### 1. Improve First-to-Second Purchase Conversion

With approximately 97% of delivered-order customers making only one purchase, the first-to-second purchase journey should be a major retention priority.

Potential strategies:

- Personalized follow-up campaigns.
- Product recommendations.
- Post-purchase engagement.
- Time-sensitive second-purchase incentives.
- Replenishment reminders where relevant.

### 2. Protect High-Value Customers

Champions and Loyal Customers should receive differentiated experiences.

Potential strategies:

- Loyalty rewards.
- VIP customer support.
- Exclusive promotions.
- Personalized product recommendations.

### 3. Reactivate At-Risk Customers

Customers who previously purchased frequently but have not purchased recently represent an important reactivation opportunity.

Potential strategies:

- Targeted email campaigns.
- Personalized discounts.
- Relevant product recommendations.
- Customer feedback campaigns.

### 4. Develop Customer Loyalty

Potential Loyalists can be encouraged to become repeat customers through personalized recommendations and customer engagement programs.

### 5. Monitor Retention Through Cohort Analysis

Track monthly customer retention to understand whether acquisition campaigns generate customers who continue purchasing.

### 6. Improve Churn Prediction

The current experimental churn models require further validation.



---

# Limitations & Future Improvements

Although the project covers multiple customer analytics workflows, several improvements could increase its analytical and business value.

### Current Limitations

- The dataset represents historical transactions from 2016–2018.
- The repeat purchase rate is specific to customers with delivered orders.
- RFM segmentation depends on quantile-based scoring and manually defined rules.
- Cohort retention depends on the observation window and eligible cohort months.
- The churn classification experiments show weak ROC-AUC performance.
- The Streamlit inactivity indicator is descriptive rather than predictive.

### Future Improvements

| Area | Proposed Improvement |
|---|---|
| Customer Segmentation | Compare RFM rules with K-Means clustering |
| Customer Lifetime Value | Develop probabilistic CLV models |
| Churn Prediction | Improve target definition and temporal validation |
| Model Evaluation | Add calibration and threshold-based evaluation |
| Customer Retention | Design controlled retention experiments |
| Explainability | Improve SHAP-based business interpretation |
| Dashboard | Add customer lifetime value and campaign ROI |
| Analytics Engineering | Automate data preparation and validation |
| Deployment | Containerize the application using Docker |
<br>
Future work should prioritize label quality, temporal validation, class imbalance, and business-relevant evaluation metrics before deployment.
---

# Key Takeaways

This project demonstrates how transactional e-commerce data can be converted into customer intelligence.

The major findings include:

- Analysis of 99,441 orders.
- Identification of 96,096 unique customers.
- A 3.00% repeat purchase rate among 93,358 delivered-order customers.
- Identification of customer segments through RFM analysis.
- Cohort-based customer retention measurement.
- Exploration of forward-looking churn classification.
- Development of an interactive Streamlit Customer360 dashboard.

The most important business insight is that customer retention represents a significant opportunity within the analyzed marketplace.

By combining customer segmentation, behavioral analytics, and retention measurement, businesses can develop more focused strategies for improving customer engagement and repeat purchasing.

---

# Author

**Rudrajit Das**

Data Science | Customer Analytics | Machine Learning | SQL | Business Intelligence

GitHub: https://github.com/rudrascience

### Project Repository

https://github.com/rudrascience/Customer_RFM-Segmentation_and_Churn_Analysis-Olist

---

*This project is intended for educational and analytical purposes. All findings are based on the historical Olist dataset and should not be interpreted as current marketplace performance.*
