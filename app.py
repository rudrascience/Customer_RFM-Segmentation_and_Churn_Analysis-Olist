"""
Olist Brazilian E-Commerce Analytics Dashboard
Run:
    pip install -r requirements.txt
    streamlit run app.py

Configure PostgreSQL using environment variables or a .env file:
    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=olist_db
    DB_USER=postgres
    DB_PASSWORD=your_password
    DB_SCHEMA=olist

Expected tables in DB_SCHEMA:
    customers, orders, order_items, payments
Optional:
    order_reviews

Important:
- Customer-level analysis uses customer_unique_id.
- Product revenue is SUM(order_items.price); freight is separate.
- Payment contribution is based on payments.payment_value.
- "At-risk" in this dashboard is a historical inactivity flag, not a trained churn model.
"""

import os
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ----------------------------- Page setup -----------------------------------
st.set_page_config(
    page_title="Olist Customer Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_dotenv()

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
    div[data-testid="stMetric"] {
        background: #f7f9fc; border: 1px solid #e7ebf2;
        padding: 14px 16px; border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SCHEMA = os.getenv("DB_SCHEMA", "olist")
# Schema is interpolated into SQL, so only allow safe PostgreSQL identifiers.
if not SCHEMA.replace("_", "").isalnum():
    st.error("DB_SCHEMA must contain only letters, numbers, and underscores.")
    st.stop()


# ----------------------------- Database -------------------------------------
@st.cache_resource
def get_engine():
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "olist_db"),
    )
    return create_engine(url, pool_pre_ping=True)


def read_sql(query: str, params=None) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection, params=params or {})


def money(value):
    if pd.isna(value):
        return "—"
    return f"R$ {value:,.2f}"


def pct(value):
    if pd.isna(value):
        return "—"
    return f"{value:,.1f}%"


# ----------------------------- SQL queries ----------------------------------
# Aggregating order items before joining avoids multiplying order-level values.
BASE_ORDER_SQL = f"""
WITH item_totals AS (
    SELECT order_id,
           SUM(price) AS product_revenue,
           SUM(freight_value) AS freight_revenue,
           COUNT(*) AS item_count
    FROM {SCHEMA}.order_items
    GROUP BY order_id
),
order_base AS (
    SELECT
        o.order_id,
        o.customer_id,
        c.customer_unique_id,
        c.customer_state,
        o.order_status,
        o.order_purchase_timestamp,
        o.order_delivered_customer_date,
        o.order_estimated_delivery_date,
        COALESCE(i.product_revenue, 0) AS product_revenue,
        COALESCE(i.freight_revenue, 0) AS freight_revenue,
        COALESCE(i.item_count, 0) AS item_count
    FROM {SCHEMA}.orders o
    JOIN {SCHEMA}.customers c ON c.customer_id = o.customer_id
    LEFT JOIN item_totals i ON i.order_id = o.order_id
)
"""

OVERVIEW_SQL = BASE_ORDER_SQL + """
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_unique_id) AS total_customers,
    COALESCE(SUM(product_revenue), 0) AS product_revenue,
    COALESCE(SUM(freight_revenue), 0) AS freight_revenue,
    COALESCE(AVG(product_revenue), 0) AS avg_product_value,
    MIN(order_purchase_timestamp) AS first_order_date,
    MAX(order_purchase_timestamp) AS last_order_date
FROM order_base
WHERE order_status = 'delivered';
"""

MONTHLY_SQL = BASE_ORDER_SQL + """
SELECT
    DATE_TRUNC('month', order_purchase_timestamp)::date AS month,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_unique_id) AS customers,
    SUM(product_revenue) AS product_revenue,
    SUM(freight_revenue) AS freight_revenue
FROM order_base
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 1;
"""

RFM_SQL = BASE_ORDER_SQL + """
, customer_rfm AS (
    SELECT
        customer_unique_id,
        MAX(customer_state) AS customer_state,
        MAX(order_purchase_timestamp) AS last_purchase,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(product_revenue) AS monetary
    FROM order_base
    WHERE order_status = 'delivered'
    GROUP BY customer_unique_id
),
reference_date AS (
    SELECT MAX(order_purchase_timestamp)::date + INTERVAL '1 day' AS snapshot_date
    FROM order_base
    WHERE order_status = 'delivered'
),
scored AS (
    SELECT
        r.*,
        (d.snapshot_date::date - r.last_purchase::date) AS recency_days,
        NTILE(5) OVER (ORDER BY (d.snapshot_date::date - r.last_purchase::date) DESC) AS r_score,
        NTILE(5) OVER (ORDER BY r.frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY r.monetary ASC) AS m_score
    FROM customer_rfm r
    CROSS JOIN reference_date d
)
SELECT *,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 4 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New / Recent Customers'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost Customers'
        WHEN r_score >= 3 AND f_score >= 2 THEN 'Potential Loyalists'
        ELSE 'Others'
    END AS segment
FROM scored;
"""

PAYMENT_SQL = f"""
SELECT
    payment_type,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS payment_records,
    SUM(payment_value) AS total_payment_value,
    AVG(payment_value) AS avg_payment_value,
    100.0 * SUM(payment_value) / NULLIF(SUM(SUM(payment_value)) OVER (), 0)
        AS contribution_pct
FROM {SCHEMA}.payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;
"""

STATE_SQL = BASE_ORDER_SQL + """
SELECT
    customer_state,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_unique_id) AS customers,
    SUM(product_revenue) AS product_revenue
FROM order_base
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY product_revenue DESC;
"""

DELIVERY_SQL = f"""
SELECT
    COUNT(*) FILTER (
        WHERE order_delivered_customer_date IS NOT NULL
          AND order_estimated_delivery_date IS NOT NULL
    ) AS delivered_with_estimate,
    COUNT(*) FILTER (
        WHERE order_delivered_customer_date > order_estimated_delivery_date
    ) AS late_orders,
    AVG(EXTRACT(EPOCH FROM (
        order_delivered_customer_date - order_purchase_timestamp
    )) / 86400.0) FILTER (
        WHERE order_status = 'delivered'
          AND order_delivered_customer_date IS NOT NULL
    ) AS avg_delivery_days,
    AVG(EXTRACT(EPOCH FROM (
        order_delivered_customer_date - order_estimated_delivery_date
    )) / 86400.0) FILTER (
        WHERE order_delivered_customer_date IS NOT NULL
          AND order_estimated_delivery_date IS NOT NULL
    ) AS avg_days_vs_estimate
FROM {SCHEMA}.orders;
"""

REVIEW_SQL = f"""
SELECT
    review_score,
    COUNT(*) AS review_count
FROM {SCHEMA}.order_reviews
WHERE review_score IS NOT NULL
GROUP BY review_score
ORDER BY review_score;
"""


# ----------------------------- Sidebar --------------------------------------
st.sidebar.title("🛒 Olist Analytics")
page = st.sidebar.radio(
    "Navigate",
    [
        "Executive Overview",
        "RFM Segmentation",
        "Payment Analysis",
        "Customer Geography",
        "Delivery Experience",
        "Data & Definitions",
    ],
)
st.sidebar.caption("Brazilian E-Commerce Public Dataset by Olist")
st.sidebar.caption(f"Database schema: `{SCHEMA}`")


# ----------------------------- Connection check ----------------------------
try:
    health = read_sql("SELECT current_database() AS db, current_schema() AS schema;")
    st.sidebar.success(f"Connected: {health.loc[0, 'db']}")
except Exception as exc:
    st.title("Olist Customer Analytics")
    st.error("Could not connect to PostgreSQL.")
    st.markdown(
        """
        **Check these items:**
        1. PostgreSQL is running.
        2. The database and schema exist.
        3. Your `.env` values are correct.
        4. The required Olist tables have been imported.
        """
    )
    st.code(
        "DB_HOST=localhost\n"
        "DB_PORT=5432\n"
        "DB_NAME=olist_db\n"
        "DB_USER=postgres\n"
        "DB_PASSWORD=your_password\n"
        "DB_SCHEMA=olist",
        language="text",
    )
    st.exception(exc)
    st.stop()


# ----------------------------- Executive overview ---------------------------
if page == "Executive Overview":
    st.title("Executive Overview")
    st.write("A high-level view of delivered orders, customers, revenue, and sales trends.")

    try:
        kpi = read_sql(OVERVIEW_SQL).iloc[0]
        monthly = read_sql(MONTHLY_SQL)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Delivered orders", f"{int(kpi.total_orders):,}")
        c2.metric("Unique customers", f"{int(kpi.total_customers):,}")
        c3.metric("Product revenue", money(kpi.product_revenue))
        c4.metric("Average product value / order", money(kpi.avg_product_value))

        st.caption(
            f"Purchase history: {pd.to_datetime(kpi.first_order_date).date()} "
            f"to {pd.to_datetime(kpi.last_order_date).date()}. "
            "Revenue shown here is item price only; freight is reported separately."
        )

        if not monthly.empty:
            left, right = st.columns(2)
            with left:
                fig = px.line(
                    monthly, x="month", y="product_revenue",
                    markers=True, title="Monthly product revenue",
                    labels={"month": "Month", "product_revenue": "Product revenue (R$)"},
                )
                st.plotly_chart(fig, use_container_width=True)
            with right:
                fig = px.bar(
                    monthly, x="month", y="orders",
                    title="Monthly delivered orders",
                    labels={"month": "Month", "orders": "Orders"},
                )
                st.plotly_chart(fig, use_container_width=True)

            st.subheader("Monthly performance")
            show = monthly.copy()
            show["product_revenue"] = show["product_revenue"].map(money)
            show["freight_revenue"] = show["freight_revenue"].map(money)
            st.dataframe(show, use_container_width=True, hide_index=True)
    except Exception as exc:
        st.error("Could not load overview metrics. Confirm the required table names and columns.")
        st.exception(exc)


# ----------------------------- RFM segmentation -----------------------------
elif page == "RFM Segmentation":
    st.title("Customer RFM Segmentation")
    st.write(
        "RFM is calculated at the customer level using `customer_unique_id` "
        "and delivered orders only."
    )
    try:
        rfm = read_sql(RFM_SQL)
        if rfm.empty:
            st.warning("No delivered customer orders were found.")
        else:
            segment_counts = (
                rfm.groupby("segment", as_index=False)
                .agg(customers=("customer_unique_id", "nunique"),
                     revenue=("monetary", "sum"))
                .sort_values("customers", ascending=False)
            )
            total_customers = rfm["customer_unique_id"].nunique()
            total_revenue = rfm["monetary"].sum()

            a, b, c = st.columns(3)
            a.metric("Customers scored", f"{total_customers:,}")
            b.metric("Product revenue", money(total_revenue))
            c.metric("Segments", f"{rfm['segment'].nunique():,}")

            left, right = st.columns(2)
            with left:
                fig = px.bar(
                    segment_counts, x="segment", y="customers",
                    title="Customers by RFM segment",
                    labels={"segment": "Segment", "customers": "Customers"},
                )
                st.plotly_chart(fig, use_container_width=True)
            with right:
                fig = px.pie(
                    segment_counts, names="segment", values="revenue",
                    title="Product revenue contribution by segment",
                    hole=0.45,
                )
                st.plotly_chart(fig, use_container_width=True)

            chosen = st.multiselect(
                "Filter segments",
                sorted(rfm["segment"].dropna().unique()),
                default=sorted(rfm["segment"].dropna().unique()),
            )
            filtered = rfm[rfm["segment"].isin(chosen)].copy()

            st.subheader("RFM customer table")
            display_cols = [
                "customer_unique_id", "customer_state", "recency_days",
                "frequency", "monetary", "r_score", "f_score", "m_score", "segment",
            ]
            st.dataframe(
                filtered[display_cols].sort_values(
                    ["monetary", "frequency"], ascending=False
                ),
                use_container_width=True,
                hide_index=True,
            )
            st.download_button(
                "Download filtered RFM data (CSV)",
                filtered[display_cols].to_csv(index=False).encode("utf-8"),
                file_name="olist_rfm_segments.csv",
                mime="text/csv",
            )

            st.info(
                "RFM segment labels are rule-based business heuristics. "
                "They are useful for prioritization, but should be validated against campaign outcomes."
            )
    except Exception as exc:
        st.error("RFM query failed. Check that customers, orders, and order_items are loaded.")
        st.exception(exc)


# ----------------------------- Payment analysis -----------------------------
elif page == "Payment Analysis":
    st.title("Payment Method Contribution")
    st.write(
        "Contribution is calculated from `payments.payment_value`. "
        "An order can use more than one payment type, so order counts across payment types can overlap."
    )
    try:
        payments = read_sql(PAYMENT_SQL)
        if payments.empty:
            st.warning("No payment records found.")
        else:
            c1, c2 = st.columns(2)
            c1.metric("Payment methods", f"{payments['payment_type'].nunique():,}")
            c2.metric("Total payment value", money(payments["total_payment_value"].sum()))

            left, right = st.columns(2)
            with left:
                fig = px.bar(
                    payments, x="payment_type", y="total_payment_value",
                    title="Payment value by method",
                    labels={"payment_type": "Payment method",
                            "total_payment_value": "Payment value (R$)"},
                    text_auto=".2s",
                )
                st.plotly_chart(fig, use_container_width=True)
            with right:
                fig = px.pie(
                    payments, names="payment_type", values="total_payment_value",
                    title="Payment method contribution", hole=0.45,
                )
                st.plotly_chart(fig, use_container_width=True)

            table = payments.copy()
            table["total_payment_value"] = table["total_payment_value"].map(money)
            table["avg_payment_value"] = table["avg_payment_value"].map(money)
            table["contribution_pct"] = table["contribution_pct"].map(pct)
            st.dataframe(table, use_container_width=True, hide_index=True)
            st.download_button(
                "Download payment analysis (CSV)",
                payments.to_csv(index=False).encode("utf-8"),
                file_name="olist_payment_method_analysis.csv",
                mime="text/csv",
            )
    except Exception as exc:
        st.error("Payment analysis query failed. Check the payments table and its columns.")
        st.exception(exc)


# ----------------------------- Geography ------------------------------------
elif page == "Customer Geography":
    st.title("Customer Geography")
    st.write("Delivered-order performance by customer state.")
    try:
        states = read_sql(STATE_SQL)
        if states.empty:
            st.warning("No delivered orders found.")
        else:
            fig = px.bar(
                states.head(15).sort_values("product_revenue"),
                x="product_revenue", y="customer_state", orientation="h",
                title="Top 15 states by product revenue",
                labels={"product_revenue": "Product revenue (R$)",
                        "customer_state": "Customer state"},
            )
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(states, use_container_width=True, hide_index=True)
            st.download_button(
                "Download state performance (CSV)",
                states.to_csv(index=False).encode("utf-8"),
                file_name="olist_state_performance.csv",
                mime="text/csv",
            )
    except Exception as exc:
        st.error("Geography query failed.")
        st.exception(exc)


# ----------------------------- Delivery experience --------------------------
elif page == "Delivery Experience":
    st.title("Delivery Experience")
    st.write("Delivery performance is calculated from order timestamps.")
    try:
        delivery = read_sql(DELIVERY_SQL).iloc[0]
        total = int(delivery.delivered_with_estimate or 0)
        late = int(delivery.late_orders or 0)
        late_rate = (late / total * 100) if total else 0

        a, b, c = st.columns(3)
        a.metric("Orders with delivery estimate", f"{total:,}")
        b.metric("Late deliveries", f"{late:,}")
        c.metric("Late delivery rate", pct(late_rate))
        d, e = st.columns(2)
        d.metric(
            "Average delivery time",
            f"{delivery.avg_delivery_days:,.1f} days"
            if pd.notna(delivery.avg_delivery_days) else "—",
        )
        e.metric(
            "Average days vs estimate",
            f"{delivery.avg_days_vs_estimate:,.1f} days"
            if pd.notna(delivery.avg_days_vs_estimate) else "—",
        )
        st.caption(
            "Positive average days vs estimate means delivery was later than estimated; "
            "negative means earlier."
        )

        # Reviews are optional in the imported database.
        try:
            reviews = read_sql(REVIEW_SQL)
            if not reviews.empty:
                fig = px.bar(
                    reviews, x="review_score", y="review_count",
                    title="Review score distribution",
                    labels={"review_score": "Review score", "review_count": "Reviews"},
                )
                st.plotly_chart(fig, use_container_width=True)
        except Exception:
            st.info("Optional table `order_reviews` was not found; review chart skipped.")
    except Exception as exc:
        st.error("Delivery metrics query failed. Check the orders table date columns.")
        st.exception(exc)


# ----------------------------- Definitions ----------------------------------
elif page == "Data & Definitions":
    st.title("Data & Metric Definitions")
    st.markdown(
        """
        | Metric | Definition used in this app |
        |---|---|
        | Customer | `customer_unique_id`, not order-specific `customer_id` |
        | Delivered order | `orders.order_status = 'delivered'` |
        | Product revenue | Sum of `order_items.price` |
        | Freight | Sum of `order_items.freight_value`, shown separately |
        | Payment contribution | Sum of `payments.payment_value` by `payment_type` |
        | Recency | Days between the latest delivered purchase and the dataset snapshot date |
        | Frequency | Number of distinct delivered orders per unique customer |
        | Monetary | Sum of product prices across delivered orders per unique customer |
        | RFM scores | Quintile scores from 1 to 5, using the delivered-order customer population |
        """
    )
    st.warning(
        "The RFM snapshot date is based on the latest purchase timestamp in the dataset, "
        "not today's date. This avoids treating the historical Olist dataset as if it were live."
    )
    st.markdown(
        """
        **Important modelling note:** the At Risk / Lost labels in RFM are descriptive,
        rule-based segments. They are not a predictive churn model. For a proper churn
        model, define a historical observation window and a future outcome window,
        create time-based snapshots, and validate on a later time period.
        """
    )
    st.code(
        "pip install streamlit pandas plotly sqlalchemy psycopg2-binary python-dotenv\n"
        "streamlit run app.py",
        language="bash",
    )

st.sidebar.divider()
st.sidebar.caption("Built with Streamlit · PostgreSQL · Plotly")
