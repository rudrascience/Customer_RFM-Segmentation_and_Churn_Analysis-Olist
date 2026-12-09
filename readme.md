# Customer RFM Segmentation & Cohort Analysis | Olist E-Commerce

**Turning E-Commerce Transaction Data into Customer Intelligence Using SQL and Python**

## Project Overview

Customer acquisition is expensive. For an e-commerce business, sustainable growth depends not only on acquiring new customers but also on understanding existing customers, identifying valuable customer segments, and improving customer retention.

This project analyzes the Olist Brazilian E-Commerce dataset to understand customer purchasing behavior, measure customer value, and investigate retention patterns.

Using SQL and Python, the project focuses on customer-level analytics, RFM (Recency, Frequency, Monetary) segmentation, exploratory data analysis, and cohort-based retention analysis.

The objective is to transform raw transactional data into actionable business insights that can support customer relationship management, marketing strategies, and data-driven decision-making.

## Business Problem

An e-commerce business generates thousands of transactions, but transactional data alone does not explain customer behavior.

Business stakeholders need answers to questions such as:

- Who are our most valuable customers?
- Which customers have purchased recently?
- How frequently do customers make repeat purchases?
- Which customer segments contribute the most revenue?
- How does customer retention change over time?
- At what point do customers stop returning?
- Which customer segments should receive targeted marketing campaigns?

This project addresses these questions through structured SQL analysis and Python-based exploratory analytics.

## Business Objectives

The primary objectives are:

1. **Customer Value Analysis:** Identify high-value customers based on purchasing behavior.
2. **RFM Segmentation:** Categorize customers using Recency, Frequency, and Monetary metrics.
3. **Customer Retention:** Understand repeat purchasing patterns and customer retention over time.
4. **Cohort Analysis:** Track customer purchasing behavior based on their first purchase period.
5. **Revenue Analysis:** Understand how customer purchasing behavior contributes to overall business revenue.
6. **Business Recommendations:** Translate analytical findings into potential customer retention and marketing strategies.

## Dataset

**Source:** Olist Brazilian E-Commerce Public Dataset

The dataset contains information about orders, customers, products, sellers, payments, and reviews from a Brazilian e-commerce marketplace.

Important data entities include:

| Dataset | Description |
|---|---|
| Customers | Customer identifiers and geographic information |
| Orders | Order status and purchase timestamps |
| Order Items | Product-level order information |
| Payments | Payment methods and transaction values |
| Products | Product categories and attributes |
| Sellers | Seller information |
| Reviews | Customer review scores and feedback |
| Geolocation | Geographic coordinates and location information |

The relationships between these datasets allow customer-level purchasing behavior to be analyzed.

**Dataset source:** Kaggle – Brazilian E-Commerce Public Dataset by Olist.

## Analytical Methodology

### 1. Data Exploration and Understanding

The first stage involves understanding the dataset structure and identifying the relationships between different data entities.

Key activities include:

- Understanding table structures and data types.
- Examining missing values and duplicate records.
- Investigating order statuses.
- Understanding customer and order relationships.
- Exploring transaction and purchase patterns.

### 2. SQL-Based Data Analysis

SQL is used to organize transactional data and perform structured business analysis.

The analytical approach includes:

- Data validation and cleaning.
- Customer-level aggregation.
- Transaction analysis.
- Revenue analysis.
- Repeat purchase analysis.
- RFM metric calculation.
- Cohort-based customer analysis.

### 3. RFM Customer Segmentation

RFM analysis is a customer segmentation technique that evaluates customers using three behavioral metrics.

| Metric | Definition | Business Interpretation |
|---|---|---|
| Recency | Time since the customer's most recent purchase | How recently did the customer purchase? |
| Frequency | Number of purchases made by the customer | How often does the customer purchase? |
| Monetary | Total spending by the customer | How much revenue does the customer generate? |

Customers can be grouped into behavioral segments based on their RFM scores.

Potential business segments include:

- Champions
- Loyal Customers
- Potential Loyalists
- Recent Customers
- At Risk
- Hibernating Customers

These segments can help businesses prioritize retention campaigns and marketing investments.

### 4. Cohort Retention Analysis

Cohort analysis groups customers according to their first purchase period and tracks their subsequent purchasing activity.

This helps answer important questions:

- How many customers return after their first purchase?
- How does retention change over time?
- Which acquisition cohorts demonstrate stronger repeat purchasing behavior?
- How quickly does customer engagement decline?

Cohort analysis provides a structured way to evaluate customer retention rather than relying only on overall sales figures.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Database & Querying | PostgreSQL, SQL |
| Data Manipulation | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |
| Development Environment | Jupyter Notebook |
| Version Control | Git, GitHub |

## Repository Structure

```text
Customer_RFM-Segmentation_and_Churn_Analysis-Olist/
│
├── PostgrqSQL- RFM & Cohort/
│   └── SQL analysis files
│
├── NB1_SQL_and_EDA.ipynb
│
├── .gitignore
│
├── LICENSE
│
└── readme.md
```

## Key Business Questions

The analysis is designed to investigate the following business questions:

**Customer Behavior**
- How many customers make repeat purchases?
- What does the distribution of customer purchasing frequency look like?
- How recently are customers making purchases?

**Customer Segmentation**
- Which customers generate the highest monetary value?
- Which customers demonstrate strong purchasing engagement?
- Which segments may require retention campaigns?

**Customer Retention**
- What percentage of customers return after their initial purchase?
- How does retention change across different cohorts?
- Which customer acquisition periods demonstrate better retention?

**Revenue Analysis**
- How is revenue distributed across customers?
- Which customer groups contribute most to transaction value?
- What opportunities exist to increase repeat purchases?

## Business Recommendations

The analytical findings can support several business strategies:

| Customer Segment | Potential Business Strategy |
|---|---|
| Champions | VIP rewards, exclusive offers and referral programs |
| Loyal Customers | Loyalty programs and personalized recommendations |
| Potential Loyalists | Engagement campaigns and relevant product suggestions |
| Recent Customers | Post-purchase engagement and onboarding campaigns |
| At Risk | Targeted reactivation campaigns |
| Hibernating Customers | Carefully targeted win-back offers |

These are potential strategies based on the RFM framework. Actual campaign prioritization should be informed by the observed customer-level results.

## Project Limitations and Future Scope

The current analytical foundation can be extended into a broader customer intelligence solution.

Potential improvements include:

1. **Predictive Churn Modeling:** Develop machine learning models to identify customers at risk of becoming inactive.
2. **Customer Lifetime Value:** Estimate the potential long-term monetary value of individual customers.
3. **Advanced Segmentation:** Explore clustering algorithms such as K-Means for behavioral segmentation.
4. **Model Explainability:** Use SHAP to interpret predictive model outputs.
5. **Interactive Dashboards:** Develop Power BI dashboards for business stakeholders.
6. **Customer Intelligence Application:** Build an interactive Streamlit application for customer segmentation and retention insights.

These are proposed future enhancements, not claims about currently implemented functionality.

## Installation and Execution

### Prerequisites

- Python 3.x
- Jupyter Notebook
- PostgreSQL
- Git

### Clone the Repository

```bash
git clone https://github.com/rudrascience/Customer_RFM-Segmentation_and_Churn_Analysis-Olist.git

cd Customer_RFM-Segmentation_and_Churn_Analysis-Olist
```

### Install Python Dependencies

```bash
pip install pandas numpy matplotlib seaborn jupyter
```

Install any additional database dependencies required by the notebook.

### Run the Notebook

```bash
jupyter notebook NB1_SQL_and_EDA.ipynb
```

Execute the notebook cells sequentially after configuring the required dataset and database connections.

## Key Takeaway

This project demonstrates how transactional e-commerce data can be transformed into meaningful customer intelligence using SQL and Python.

By combining RFM segmentation with cohort retention analysis, businesses can better understand customer value, purchasing behavior, and retention patterns.

The ultimate goal is to move beyond descriptive sales reporting and build a foundation for data-driven customer relationship management.

---

## Author

**Rudra**

Data Analytics | SQL | Python | Customer Analytics | Machine Learning

GitHub: https://github.com/rudrascience

## Acknowledgements

- Olist for providing the Brazilian E-Commerce Public Dataset.
- Kaggle for hosting the dataset.
