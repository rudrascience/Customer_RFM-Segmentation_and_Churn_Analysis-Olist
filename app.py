"""
Customer360 — Olist Customer Intelligence
-----------------------------------------
A single-file Streamlit application for the Olist Brazilian E-Commerce dataset.

Run:
    pip install streamlit pandas numpy plotly
    streamlit run app.py

Upload the Olist CSV files in the sidebar. Required:
    olist_customers_dataset.csv
    olist_orders_dataset.csv
    olist_order_items_dataset.csv

Optional:
    olist_order_payments_dataset.csv
    olist_order_reviews_dataset.csv
    olist_products_dataset.csv
    product_category_name_translation.csv

Privacy: data is processed in the Streamlit session; this app does not send
uploaded data to an external service.

Important methodology note:
The "churn risk" shown here is an inactivity-based retrospective proxy
(typically 180+ days since last delivered purchase), NOT a supervised churn
prediction or proof that a customer permanently churned. The Olist dataset
ends in 2018, so results describe the historical dataset period.
"""

from pathlib import Path
import io
import re
import warnings

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore", category=FutureWarning)

st.set_page_config(
    page_title="Customer360 | Olist Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Styling ------------------------------------- #
st.markdown(
    """
    <style>
    .main {background-color: #f7f9fc;}
    [data-testid="stMetric"] {
        background: white; padding: 16px 18px; border-radius: 12px;
        border: 1px solid #e8edf4; box-shadow: 0 2px 8px rgba(20,40,80,.04);
    }
    div.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    .hero {
        padding: 1.25rem 1.5rem; border-radius: 16px; color: white;
        background: linear-gradient(115deg, #14213d 0%, #245b8f 65%, #287a8c 100%);
        margin-bottom: 1rem;
    }
    .hero h1 {margin: 0; font-size: 2rem;}
    .hero p {margin: .4rem 0 0 0; opacity: .9;}
    .note {padding: 12px 15px; background: #fff8e6; border-left: 4px solid #e6a23c;
           border-radius: 6px; color: #55451f;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------- Helpers ------------------------------------- #
def normalize_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", Path(name).name.lower())


def read_uploaded_csv(uploaded_file):
    """Read a CSV with a few common Olist encoding fallbacks."""
    raw = uploaded_file.getvalue()
    for encoding in ("utf-8", "utf-8-sig", "latin1"):
        try:
            return pd.read_csv(io.BytesIO(raw), encoding=encoding)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(io.BytesIO(raw), encoding="latin1")


def find_file(files, tokens):
    for key, frame in files.items():
        if all(token in key for token in tokens):
            return frame.copy()
    return None


def safe_datetime(series):
    return pd.to_datetime(series, errors="coerce")


def money(value):
    return f"R$ {value:,.2f}"


def score_quantile(series, ascending=True):
    """Return 1–5 quantile scores while tolerating ties and tiny samples."""
    values = pd.to_numeric(series, errors="coerce")
    if values.notna().sum() == 0:
        return pd.Series(1, index=series.index, dtype=int)
    ranks = values.rank(method="first", ascending=ascending)
    try:
        bins = min(5, int(ranks.notna().sum()))
        scores = pd.qcut(ranks, q=bins, labels=False, duplicates="drop")
        # Map ascending rank to 1..5; caller controls direction.
        result = scores.astype(float) + 1
        if bins > 1:
            result = 1 + (result - 1) * 4 / (bins - 1)
        return result.round().fillna(1).astype(int).clip(1, 5)
    except (ValueError, TypeError):
        return pd.Series(1, index=series.index, dtype=int)


def assign_segment(row):
    r, f, m = int(row["R_score"]), int(row["F_score"]), int(row["M_score"])
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 4:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "New / Recent"
    if r <= 2 and f >= 3:
        return "At Risk"
    if r <= 2 and f <= 2:
        return "Lost / Inactive"
    if r >= 3 and f <= 2:
        return "Potential Loyalists"
    return "Others"


@st.cache_data(show_spinner=False)
def build_customer_data(customers, orders, items, payments=None, reviews=None,
                        products=None, translations=None, inactivity_days=180):
    """Build one customer-level RFM table without many-to-many revenue inflation."""
    required_customers = {"customer_id", "customer_unique_id"}
    required_orders = {"order_id", "customer_id", "order_status", "order_purchase_timestamp"}
    required_items = {"order_id", "price", "freight_value"}

    for label, frame, required in [
        ("customers", customers, required_customers),
        ("orders", orders, required_orders),
        ("order items", items, required_items),
    ]:
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(f"{label} is missing required columns: {', '.join(sorted(missing))}")

    c = customers.copy()
    o = orders.copy()
    i = items.copy()

    o["order_purchase_timestamp"] = safe_datetime(o["order_purchase_timestamp"])
    o = o.dropna(subset=["order_id", "customer_id", "order_purchase_timestamp"])
    i["price"] = pd.to_numeric(i["price"], errors="coerce").fillna(0)
    i["freight_value"] = pd.to_numeric(i["freight_value"], errors="coerce").fillna(0)

    # Aggregate each fact table to order grain before joining.
    item_order = (
        i.groupby("order_id", as_index=False)
        .agg(product_revenue=("price", "sum"), freight_revenue=("freight_value", "sum"),
             item_count=("order_id", "size"))
    )

    order_level = o.merge(item_order, on="order_id", how="left")
    order_level[["product_revenue", "freight_revenue", "item_count"]] = (
        order_level[["product_revenue", "freight_revenue", "item_count"]].fillna(0)
    )

    # Keep delivered orders for completed-purchase RFM.
    delivered = order_level[order_level["order_status"].eq("delivered")].copy()
    if delivered.empty:
        raise ValueError("No delivered orders were found. Check the order_status values and source files.")

    # Customer dimension can contain one order-specific customer_id per order.
    customer_cols = ["customer_id", "customer_unique_id"]
    for col in ["customer_city", "customer_state"]:
        if col in c.columns:
            customer_cols.append(col)
    c = c[customer_cols].drop_duplicates("customer_id")
    delivered = delivered.merge(c, on="customer_id", how="left")
    delivered = delivered.dropna(subset=["customer_unique_id"])

    analysis_date = delivered["order_purchase_timestamp"].max().normalize() + pd.Timedelta(days=1)

    agg = (
        delivered.groupby("customer_unique_id")
        .agg(
            last_purchase_date=("order_purchase_timestamp", "max"),
            first_purchase_date=("order_purchase_timestamp", "min"),
            frequency=("order_id", "nunique"),
            monetary=("product_revenue", "sum"),
            total_freight=("freight_revenue", "sum"),
            total_items=("item_count", "sum"),
        )
        .reset_index()
    )
    agg["recency"] = (analysis_date - agg["last_purchase_date"].dt.normalize()).dt.days
    agg["avg_order_value"] = agg["monetary"] / agg["frequency"].replace(0, np.nan)
    agg["analysis_date"] = analysis_date
    agg["repeat_customer"] = agg["frequency"] > 1
    agg["inactivity_risk"] = np.where(agg["recency"] >= inactivity_days, "High",
                               np.where(agg["recency"] >= inactivity_days * 0.6, "Medium", "Low"))

    # Customer state/city from the latest available customer record.
    dim = (
        delivered.sort_values("order_purchase_timestamp")
        .groupby("customer_unique_id")
        .tail(1)[["customer_unique_id"] + [x for x in ["customer_state", "customer_city"] if x in delivered.columns]]
    )
    agg = agg.merge(dim, on="customer_unique_id", how="left")

    # RFM scoring: lower recency is better; higher frequency/monetary is better.
    agg["R_score"] = score_quantile(agg["recency"], ascending=False)
    agg["F_score"] = score_quantile(agg["frequency"], ascending=True)
    agg["M_score"] = score_quantile(agg["monetary"], ascending=True)
    agg["RFM_score"] = (
        agg["R_score"].astype(str) + agg["F_score"].astype(str) + agg["M_score"].astype(str)
    )
    agg["customer_segment"] = agg.apply(assign_segment, axis=1)

    # Optional review summary, aggregated to order grain first.
    if reviews is not None and {"order_id", "review_score"}.issubset(reviews.columns):
        rv = reviews.copy()
        rv["review_score"] = pd.to_numeric(rv["review_score"], errors="coerce")
        rv_order = rv.groupby("order_id", as_index=False).agg(order_review_score=("review_score", "mean"))
        rev_customer = (
            delivered[["order_id", "customer_unique_id"]]
            .merge(rv_order, on="order_id", how="left")
            .groupby("customer_unique_id", as_index=False)
            .agg(avg_review_score=("order_review_score", "mean"))
        )
        agg = agg.merge(rev_customer, on="customer_unique_id", how="left")

    # Optional category summary, with item revenue preserved at item grain.
    if products is not None and {"product_id", "product_category_name"}.issubset(products.columns):
        if {"order_id", "product_id", "price"}.issubset(i.columns):
            prod = products[["product_id", "product_category_name"]].drop_duplicates("product_id")
            cat_items = i.merge(prod, on="product_id", how="left")
            if translations is not None and {
                "product_category_name", "product_category_name_english"
            }.issubset(translations.columns):
                cat_items = cat_items.merge(
                    translations[["product_category_name", "product_category_name_english"]]
                    .drop_duplicates("product_category_name"),
                    on="product_category_name", how="left"
                )
                cat_items["category"] = cat_items["product_category_name_english"].fillna(
                    cat_items["product_category_name"]
                )
            else:
                cat_items["category"] = cat_items["product_category_name"]
            cat_order = (
                cat_items.groupby("order_id", as_index=False)
                .agg(top_category=("category", lambda x: x.dropna().mode().iloc[0] if not x.dropna().empty else "Unknown"))
            )
            cat_customer = (
                delivered[["order_id", "customer_unique_id"]]
                .merge(cat_order, on="order_id", how="left")
                .groupby("customer_unique_id", as_index=False)
                .agg(most_common_category=("top_category", lambda x: x.dropna().mode().iloc[0] if not x.dropna().empty else "Unknown"))
            )
            agg = agg.merge(cat_customer, on="customer_unique_id", how="left")

    # Monthly revenue and order-level data for trend charts.
    monthly = delivered.copy()
    monthly["month"] = monthly["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    monthly = monthly.groupby("month", as_index=False).agg(
        product_revenue=("product_revenue", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"),
    )

    status = order_level.groupby("order_status", as_index=False).agg(orders=("order_id", "nunique"))
    return agg, monthly, status, delivered, analysis_date


# ----------------------------- Sidebar ------------------------------------- #
with st.sidebar:
    st.markdown("## 📊 Customer360")
    st.caption("Olist customer intelligence workspace")
    st.markdown("---")
    st.markdown("### 1. Upload Olist data")
    uploads = st.file_uploader(
        "Select the Olist CSV files",
        type=["csv"],
        accept_multiple_files=True,
        help="Upload the original CSVs. At minimum, customers, orders and order_items are required.",
    )
    st.markdown("---")
    inactivity_days = st.slider(
        "Inactivity threshold (days)", min_value=60, max_value=365, value=180, step=30,
        help="Used only for the descriptive inactivity-risk proxy.",
    )
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["Executive Overview", "RFM Segmentation", "Churn / Inactivity Risk",
         "Customer Explorer", "Delivery & Reviews", "Data Quality"],
    )
    st.markdown("---")
    st.caption("Built for portfolio and analytical demonstration.")

# ----------------------------- Load data ----------------------------------- #
if not uploads:
    st.markdown(
        """
        <div class="hero">
          <h1>Customer360 — Predictive Customer Intelligence</h1>
          <p>RFM segmentation · Customer value · Inactivity risk · E-commerce insights</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info("Upload the Olist CSV files in the sidebar to start exploring the dashboard.")
    st.markdown("### Required files")
    st.markdown(
        "- `olist_customers_dataset.csv`\n"
        "- `olist_orders_dataset.csv`\n"
        "- `olist_order_items_dataset.csv`"
    )
    st.markdown("### Optional files")
    st.markdown(
        "- `olist_order_reviews_dataset.csv`\n"
        "- `olist_products_dataset.csv`\n"
        "- `product_category_name_translation.csv`\n"
        "- `olist_order_payments_dataset.csv`"
    )
    st.markdown(
        '<div class="note"><b>Methodology:</b> This app calculates RFM from delivered orders. '
        'The inactivity indicator is a historical recency-based proxy, not a trained churn model. '
        'The dataset covers a historical period ending in 2018.</div>',
        unsafe_allow_html=True,
    )
    st.stop()

try:
    with st.spinner("Reading and preparing Olist data..."):
        file_frames = {}
        for uploaded in uploads:
            file_frames[normalize_name(uploaded.name)] = read_uploaded_csv(uploaded)

        customers = find_file(file_frames, ["customers"])
        orders = find_file(file_frames, ["orders"])
        items = find_file(file_frames, ["orderitems"])
        payments = find_file(file_frames, ["payments"])
        reviews = find_file(file_frames, ["reviews"])
        products = find_file(file_frames, ["products"])
        translations = find_file(file_frames, ["translation"])

        missing = [
            name for name, frame in [
                ("customers", customers), ("orders", orders), ("order_items", items)
            ] if frame is None
        ]
        if missing:
            st.error("Missing required file(s): " + ", ".join(missing))
            st.stop()

        customer_data, monthly_data, status_data, delivered_orders, analysis_date = build_customer_data(
            customers, orders, items, payments, reviews, products, translations, inactivity_days
        )

except Exception as exc:
    st.error(f"Could not prepare the uploaded data: {exc}")
    st.exception(exc)
    st.stop()

# ----------------------------- Shared filters ----------------------------- #
with st.sidebar:
    st.markdown("### 2. Filter customers")
    segment_options = sorted(customer_data["customer_segment"].dropna().unique().tolist())
    selected_segments = st.multiselect(
        "RFM segments", segment_options, default=segment_options
    )
    state_options = sorted(customer_data["customer_state"].dropna().unique().tolist()) if "customer_state" in customer_data else []
    selected_states = st.multiselect("States", state_options, default=state_options) if state_options else []
    min_recency, max_recency = int(customer_data["recency"].min()), int(customer_data["recency"].max())
    recency_range = st.slider(
        "Recency range (days)", min_value=min_recency, max_value=max_recency,
        value=(min_recency, max_recency)
    )

filtered = customer_data[
    customer_data["customer_segment"].isin(selected_segments)
    & customer_data["recency"].between(recency_range[0], recency_range[1])
].copy()
if selected_states and "customer_state" in filtered.columns:
    filtered = filtered[filtered["customer_state"].isin(selected_states)]

# ----------------------------- Header -------------------------------------- #
st.markdown(
    f"""
    <div class="hero">
      <h1>Customer360 — {page}</h1>
      <p>Historical analysis date: {analysis_date.strftime('%d %b %Y')} · "
      "Delivered-order RFM · {len(filtered):,} customers in current filter</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No customers match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# ----------------------------- Pages --------------------------------------- #
if page == "Executive Overview":
    total_customers = filtered["customer_unique_id"].nunique()
    total_revenue = filtered["monetary"].sum()
    repeat_rate = filtered["repeat_customer"].mean() * 100
    avg_order_value = filtered["avg_order_value"].mean()
    avg_recency = filtered["recency"].mean()

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Customers", f"{total_customers:,}")
    k2.metric("Product revenue", money(total_revenue))
    k3.metric("Repeat customer rate", f"{repeat_rate:.1f}%")
    k4.metric("Avg. customer order value", money(avg_order_value))
    k5.metric("Avg. recency", f"{avg_recency:.0f} days")

    left, right = st.columns((1.5, 1))
    with left:
        trend = monthly_data.copy()
        fig = px.line(
            trend, x="month", y="product_revenue", markers=True,
            title="Monthly product revenue (delivered orders)",
            labels={"month": "Purchase month", "product_revenue": "Product revenue (R$)"},
        )
        fig.update_layout(hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        seg = filtered.groupby("customer_segment", as_index=False).agg(
            customers=("customer_unique_id", "nunique")
        ).sort_values("customers", ascending=False)
        fig = px.pie(seg, names="customer_segment", values="customers",
                     hole=.55, title="Customer segment mix")
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        revenue_seg = filtered.groupby("customer_segment", as_index=False).agg(
            revenue=("monetary", "sum")
        ).sort_values("revenue", ascending=True)
        fig = px.bar(revenue_seg, x="revenue", y="customer_segment", orientation="h",
                     title="Product revenue by RFM segment",
                     labels={"revenue": "Product revenue (R$)", "customer_segment": "Segment"})
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.histogram(filtered, x="recency", nbins=35, title="Customer recency distribution",
                           labels={"recency": "Days since last delivered purchase"})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Segment performance")
    segment_table = filtered.groupby("customer_segment", as_index=False).agg(
        customers=("customer_unique_id", "nunique"),
        revenue=("monetary", "sum"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
    )
    segment_table["revenue_share_pct"] = 100 * segment_table["revenue"] / segment_table["revenue"].sum()
    st.dataframe(
        segment_table.style.format({
            "revenue": "R$ {:,.2f}", "avg_recency": "{:.1f}", "avg_frequency": "{:.2f}",
            "avg_monetary": "R$ {:,.2f}", "revenue_share_pct": "{:.1f}%"
        }),
        use_container_width=True, hide_index=True
    )

elif page == "RFM Segmentation":
    st.subheader("RFM methodology")
    st.caption(
        "Recency = days since the latest delivered purchase. Frequency = distinct delivered orders. "
        "Monetary = sum of item prices, excluding freight. Scores are relative quintiles within the uploaded dataset."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Mean recency", f"{filtered['recency'].mean():.1f} days")
    c2.metric("Mean frequency", f"{filtered['frequency'].mean():.2f}")
    c3.metric("Mean monetary value", money(filtered["monetary"].mean()))

    left, right = st.columns(2)
    with left:
        heat = filtered.pivot_table(
            index="R_score", columns="F_score", values="monetary", aggfunc="mean"
        ).sort_index(ascending=False)
        fig = px.imshow(
            heat, text_auto=".0f", aspect="auto", color_continuous_scale="Blues",
            labels=dict(x="Frequency score", y="Recency score", color="Avg. monetary (R$)"),
            title="Average monetary value by R/F score",
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.scatter(
            filtered, x="frequency", y="monetary", color="customer_segment",
            size="monetary", size_max=28, hover_data=["recency", "RFM_score"],
            title="Customer frequency vs. monetary value",
            labels={"frequency": "Delivered orders", "monetary": "Product revenue (R$)"},
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Customer segments")
    seg = filtered.groupby("customer_segment", as_index=False).agg(
        customers=("customer_unique_id", "nunique"),
        revenue=("monetary", "sum"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
    )
    seg["revenue_share_pct"] = 100 * seg["revenue"] / seg["revenue"].sum()
    st.dataframe(seg.sort_values("revenue", ascending=False).style.format({
        "revenue": "R$ {:,.2f}", "avg_recency": "{:.1f}", "avg_frequency": "{:.2f}",
        "avg_monetary": "R$ {:,.2f}", "revenue_share_pct": "{:.1f}%"
    }), use_container_width=True, hide_index=True)

    st.subheader("Customer-level RFM records")
    cols = ["customer_unique_id", "customer_segment", "recency", "frequency", "monetary",
            "R_score", "F_score", "M_score", "RFM_score"]
    st.dataframe(filtered[cols].sort_values("monetary", ascending=False),
                 use_container_width=True, hide_index=True)

elif page == "Churn / Inactivity Risk":
    st.markdown(
        '<div class="note"><b>Interpretation:</b> This page reports a recency-based inactivity-risk proxy. '
        'It is not a trained churn classifier, does not estimate a calibrated probability, and cannot establish '
        'whether a customer permanently churned. A genuine predictive model needs time-based feature snapshots '
        'and a future observation label.</div>',
        unsafe_allow_html=True,
    )
    risk_order = ["High", "Medium", "Low"]
    risk_counts = filtered["inactivity_risk"].value_counts().reindex(risk_order, fill_value=0)
    a, b, c = st.columns(3)
    a.metric(f"High risk (≥ {inactivity_days} days)", f"{risk_counts['High']:,}")
    b.metric("Medium risk", f"{risk_counts['Medium']:,}")
    c.metric("Low risk", f"{risk_counts['Low']:,}")

    left, right = st.columns(2)
    with left:
        risk_frame = risk_counts.rename_axis("risk").reset_index(name="customers")
        fig = px.bar(risk_frame, x="risk", y="customers", color="risk",
                     category_orders={"risk": risk_order}, title="Inactivity-risk distribution")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.box(filtered, x="inactivity_risk", y="monetary", color="inactivity_risk",
                     category_orders={"inactivity_risk": risk_order},
                     title="Historical customer revenue by inactivity risk",
                     labels={"monetary": "Product revenue (R$)", "inactivity_risk": "Risk"})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("High-value customers with elevated inactivity")
    high_value_cutoff = filtered["monetary"].quantile(.75)
    priority = filtered[
        (filtered["inactivity_risk"].isin(["High", "Medium"]))
        & (filtered["monetary"] >= high_value_cutoff)
    ].sort_values(["recency", "monetary"], ascending=[False, False])
    st.caption(f"Priority list: medium/high inactivity risk and monetary value at or above the filtered 75th percentile ({money(high_value_cutoff)}).")
    display_cols = ["customer_unique_id", "customer_segment", "recency", "frequency",
                    "monetary", "inactivity_risk"]
    st.dataframe(priority[display_cols], use_container_width=True, hide_index=True)
    st.download_button(
        "Download priority retention list",
        priority[display_cols].to_csv(index=False).encode("utf-8"),
        file_name="customer360_priority_retention_list.csv",
        mime="text/csv",
    )

elif page == "Customer Explorer":
    st.subheader("Find an individual customer")
    search = st.text_input("Search by customer_unique_id", placeholder="Paste a customer unique ID")
    if search.strip():
        matches = filtered[
            filtered["customer_unique_id"].astype(str).str.contains(search.strip(), case=False, na=False)
        ]
    else:
        matches = filtered.sort_values("monetary", ascending=False).head(100)

    st.caption(f"Showing {len(matches):,} matching customers.")
    st.dataframe(matches, use_container_width=True, hide_index=True)

    if not matches.empty:
        chosen = st.selectbox(
            "Select customer profile",
            matches["customer_unique_id"].astype(str).tolist()
        )
        profile = matches[matches["customer_unique_id"].astype(str).eq(chosen)].iloc[0]
        st.markdown("### Customer profile")
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("RFM segment", profile["customer_segment"])
        p2.metric("Product revenue", money(profile["monetary"]))
        p3.metric("Delivered orders", int(profile["frequency"]))
        p4.metric("Recency", f"{int(profile['recency'])} days")
        details = {
            "Customer ID": profile["customer_unique_id"],
            "First delivered purchase": str(profile["first_purchase_date"]),
            "Last delivered purchase": str(profile["last_purchase_date"]),
            "RFM score": profile["RFM_score"],
            "Inactivity risk": profile["inactivity_risk"],
            "Average order value": money(profile["avg_order_value"]),
            "Total freight": money(profile["total_freight"]),
            "Total items": int(profile["total_items"]),
        }
        if "customer_state" in profile.index:
            details["State"] = profile.get("customer_state", "")
        if "avg_review_score" in profile.index:
            details["Average review score"] = (
                round(profile["avg_review_score"], 2)
                if pd.notna(profile["avg_review_score"]) else "N/A"
            )
        st.json(details)
    st.download_button(
        "Download filtered customer data",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="customer360_filtered_customers.csv",
        mime="text/csv",
    )

elif page == "Delivery & Reviews":
    st.subheader("Delivery performance and customer experience")
    delivered = delivered_orders.copy()
    required_dates = {"order_purchase_timestamp", "order_delivered_customer_date",
                      "order_estimated_delivery_date"}
    if required_dates.issubset(orders.columns):
        raw_orders = orders.copy()
        raw_orders["order_purchase_timestamp"] = safe_datetime(raw_orders["order_purchase_timestamp"])
        raw_orders["order_delivered_customer_date"] = safe_datetime(raw_orders["order_delivered_customer_date"])
        raw_orders["order_estimated_delivery_date"] = safe_datetime(raw_orders["order_estimated_delivery_date"])
        delivered_dates = raw_orders[
            raw_orders["order_status"].eq("delivered")
        ].dropna(subset=["order_delivered_customer_date", "order_estimated_delivery_date"]).copy()
        delivered_dates["delivery_days"] = (
            delivered_dates["order_delivered_customer_date"] - delivered_dates["order_purchase_timestamp"]
        ).dt.days
        delivered_dates["delay_days"] = (
            delivered_dates["order_delivered_customer_date"] - delivered_dates["order_estimated_delivery_date"]
        ).dt.days
        delivered_dates["delivery_result"] = np.where(
            delivered_dates["delay_days"] > 0, "Late", "On time / early"
        )
        d1, d2, d3 = st.columns(3)
        d1.metric("Orders with delivery dates", f"{len(delivered_dates):,}")
        d2.metric("Average delivery duration", f"{delivered_dates['delivery_days'].mean():.1f} days")
        d3.metric("Late delivery rate", f"{(delivered_dates['delivery_result'].eq('Late').mean() * 100):.1f}%")
        left, right = st.columns(2)
        with left:
            fig = px.histogram(delivered_dates, x="delivery_days", nbins=40,
                               title="Purchase-to-delivery duration",
                               labels={"delivery_days": "Days"})
            st.plotly_chart(fig, use_container_width=True)
        with right:
            counts = delivered_dates["delivery_result"].value_counts().rename_axis("result").reset_index(name="orders")
            fig = px.pie(counts, names="result", values="orders", hole=.5,
                         title="Delivery performance")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Order delivery dates are unavailable in the uploaded orders file.")

    if "avg_review_score" in customer_data.columns:
        review_data = filtered.dropna(subset=["avg_review_score"])
        if not review_data.empty:
            fig = px.histogram(review_data, x="avg_review_score", nbins=5,
                               title="Average customer review score",
                               labels={"avg_review_score": "Average review score"})
            st.plotly_chart(fig, use_container_width=True)
            st.metric("Mean review score", f"{review_data['avg_review_score'].mean():.2f} / 5")
        else:
            st.info("No usable review scores were found.")
    else:
        st.info("Upload `olist_order_reviews_dataset.csv` to enable review analysis.")

    if "most_common_category" in customer_data.columns:
        cat = filtered["most_common_category"].value_counts().head(15).rename_axis("category").reset_index(name="customers")
        fig = px.bar(cat.sort_values("customers"), x="customers", y="category", orientation="h",
                     title="Most common customer product category")
        st.plotly_chart(fig, use_container_width=True)

elif page == "Data Quality":
    st.subheader("Uploaded dataset inventory")
    inventory = []
    for filename, frame in file_frames.items():
        inventory.append({
            "file": filename,
            "rows": len(frame),
            "columns": len(frame.columns),
            "missing_cells": int(frame.isna().sum().sum()),
            "duplicate_rows": int(frame.duplicated().sum()),
        })
    st.dataframe(pd.DataFrame(inventory), use_container_width=True, hide_index=True)

    st.subheader("Customer analytics validation")
    checks = [
        ("Unique customer profiles", customer_data["customer_unique_id"].nunique()),
        ("Delivered customer profiles", len(customer_data)),
        ("Duplicate customer_unique_id in RFM", int(customer_data["customer_unique_id"].duplicated().sum())),
        ("Negative recency records", int((customer_data["recency"] < 0).sum())),
        ("Missing monetary values", int(customer_data["monetary"].isna().sum())),
        ("Negative monetary values", int((customer_data["monetary"] < 0).sum())),
        ("Delivered orders used", delivered_orders["order_id"].nunique()),
        ("Analysis reference date", analysis_date.strftime("%Y-%m-%d")),
    ]
    st.dataframe(pd.DataFrame(checks, columns=["Check", "Result"]),
                 use_container_width=True, hide_index=True)

    st.subheader("Data definitions")
    st.markdown(
        """
        - **Customer key:** `customer_unique_id`, which identifies the underlying customer across order-specific customer records.
        - **Purchase population:** orders with `order_status = delivered`.
        - **Frequency:** distinct delivered orders per unique customer.
        - **Monetary:** sum of item `price`; freight is kept separately and not added to product revenue.
        - **Recency:** days between the reference date (latest delivered purchase date + one day) and the customer's latest delivered purchase.
        - **RFM scores:** relative quintile scores calculated within the uploaded data; they are not fixed business thresholds.
        - **Inactivity risk:** descriptive recency bands, not a predictive churn probability.
        """
    )

# ----------------------------- Footer / Export ----------------------------- #
st.markdown("---")
left, right = st.columns([3, 1])
with left:
    st.caption(
        "Customer360 · Olist Brazilian E-Commerce · RFM based on delivered orders · "
        "Historical analysis, not a live customer feed."
    )
with right:
    st.download_button(
        "⬇ Export current RFM data",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="customer360_rfm_export.csv",
        mime="text/csv",
        use_container_width=True,
    )
