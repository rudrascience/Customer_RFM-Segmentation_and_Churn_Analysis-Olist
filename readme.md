```
olist-customer-intelligence/
│
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
│
├── configs/
│   └── config.yaml
│
├── data/
│   ├── raw/
│   │   └── README.md
│   ├── processed/
│   │   └── README.md
│   └── README.md
│
├── notebooks/
│   ├── 01_data_quality_and_exploration.ipynb
│   ├── 02_customer_analytics.ipynb
│   ├── 03_rfm_segmentation.ipynb
│   ├── 04_cohort_retention.ipynb
│   ├── 05_churn_label_and_features.ipynb
│   ├── 06_churn_modeling.ipynb
│   ├── 07_model_explainability.ipynb
│   └── 08_retention_strategy_simulation.ipynb
│
├── src/
│   ├── data/
│   │   ├── load_data.py
│   │   └── validate_data.py
│   │
│   ├── features/
│   │   ├── customer_features.py
│   │   ├── rfm_features.py
│   │   └── churn_features.py
│   │
│   ├── segmentation/
│   │   └── rfm_segmentation.py
│   │
│   ├── modeling/
│   │   ├── train.py
│   │   ├── evaluate.py
│   │   └── predict.py
│   │
│   ├── evaluation/
│   │   └── business_metrics.py
│   │
│   └── retention/
│       └── campaign_simulator.py
│
├── sql/
│   ├── 01_data_quality.sql
│   ├── 02_customer_metrics.sql
│   ├── 03_rfm_analysis.sql
│   └── 04_cohort_retention.sql
│
├── models/
│   └── README.md
│
├── reports/
│   └── figures/
│
├── app/
│   └── streamlit_app.py
│
└── tests/
    ├── test_features.py
    └── test_data_validation.py



