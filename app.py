
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Retail Sales Intelligence",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. THEME COLORS
# =========================================================

BG = "#171A19"
CARD = "#252B28"
GREEN = "#57D69A"
GOLD = "#F4C95D"
ORANGE = "#E58B72"
PURPLE = "#B7A0E8"
WHITE = "#FFFFFF"
MUTED = "#A8B3AC"

PALETTE = [GREEN, GOLD, ORANGE, PURPLE, "#D6DDD8", "#8BBF9F"]

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = PALETTE

# =========================================================
# 3. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.stApp {
    background-color: #171A19;
    color: #FFFFFF;
}

[data-testid="stSidebar"] {
    background-color: #202522;
    border-right: 1px solid #39443D;
}

.block-container {
    max-width: 1550px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    background: #252B28;
    border: 1px solid #39443D;
    padding: 18px;
    border-radius: 14px;
}

[data-testid="stMetricLabel"] {
    color: #A8B3AC;
}

[data-testid="stMetricValue"] {
    color: #57D69A;
}

h1, h2, h3 {
    color: #FFFFFF;
}

.stButton button,
.stDownloadButton button {
    background-color: #57D69A;
    color: #171A19;
    border: none;
    border-radius: 8px;
    font-weight: 600;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background-color: #8AE8B8;
    color: #171A19;
}

div[data-baseweb="select"] > div {
    background-color: #252B28;
    border-color: #46544A;
}

hr {
    border-color: #39443D;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# 4. DATA LOADING
# =========================================================

@st.cache_data(show_spinner="Loading retail dataset...")
def load_data():

    data = pd.read_csv(
        "Data/processed/cleaned_retail.csv.gz",
        parse_dates=["InvoiceDate"],
        low_memory=False
    )

    data["Revenue"] = pd.to_numeric(
        data["Revenue"], errors="coerce"
    )

    data["Quantity"] = pd.to_numeric(
        data["Quantity"], errors="coerce"
    )

    data["Price"] = pd.to_numeric(
        data["Price"], errors="coerce"
    )

    data["Customer ID"] = pd.to_numeric(
        data["Customer ID"], errors="coerce"
    )

    data = data.dropna(
        subset=["InvoiceDate", "Revenue", "Country"]
    )

    return data


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Dataset not found. Please check "
        "Data/processed/cleaned_retail.csv"
    )
    st.stop()

except Exception as error:
    st.error(f"Dataset loading error: {error}")
    st.stop()


# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown("# 🛒 RETAIL")
st.sidebar.caption("SALES INTELLIGENCE PLATFORM")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Executive Overview",
        "Sales Intelligence",
        "Product Intelligence",
        "Customer Intelligence",
        "Data Explorer"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("GLOBAL FILTERS")

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

all_countries = sorted(
    df["Country"].dropna().unique().tolist()
)

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=all_countries,
    default=all_countries
)

if len(date_range) != 2:
    st.warning("Please select both start and end dates.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.error("Start date must be earlier than end date.")
    st.stop()

if not selected_countries:
    st.warning("Please select at least one country.")
    st.stop()


# =========================================================
# 6. FILTER DATA
# =========================================================

filtered = df.loc[
    (df["InvoiceDate"].dt.date >= start_date)
    & (df["InvoiceDate"].dt.date <= end_date)
    & (df["Country"].isin(selected_countries))
].copy()

if filtered.empty:
    st.warning("No records found for the selected filters.")
    st.stop()


# =========================================================
# 7. COMMON BUSINESS CALCULATIONS
# =========================================================

total_revenue = filtered["Revenue"].sum()

total_orders = filtered["Invoice"].nunique()

total_customers = filtered["Customer ID"].nunique()

total_quantity = filtered["Quantity"].sum()

average_order_value = (
    total_revenue / total_orders if total_orders else 0
)

revenue_per_customer = (
    total_revenue / total_customers if total_customers else 0
)

country_sales = (
    filtered.groupby("Country", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("Invoice", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)

product_sales = (
    filtered.dropna(subset=["Description"])
    .groupby("Description", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("Invoice", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)

invoice_sales = (
    filtered.groupby("Invoice", as_index=False)
    .agg(
        Order_Revenue=("Revenue", "sum"),
        Order_Date=("InvoiceDate", "min")
    )
)

# =========================================================
# 8. COMMON CHART SETTINGS
# =========================================================

def style_chart(fig, height=400):

    fig.update_layout(
        height=height,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(
            color=WHITE,
            family="Arial"
        ),
        margin=dict(l=20, r=20, t=60, b=30),
        hoverlabel=dict(
            bgcolor="#39443D",
            font_color=WHITE
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)"
        )
    )

    fig.update_xaxes(
        gridcolor="#39443D",
        zerolinecolor="#39443D"
    )

    fig.update_yaxes(
        gridcolor="#39443D",
        zerolinecolor="#39443D"
    )

    return fig


def show_kpis():

    a, b, c, d = st.columns(4)

    a.metric(
        "TOTAL REVENUE",
        f"£{total_revenue:,.0f}"
    )

    b.metric(
        "TOTAL ORDERS",
        f"{total_orders:,}"
    )

    c.metric(
        "TOTAL CUSTOMERS",
        f"{total_customers:,}"
    )

    d.metric(
        "AVERAGE ORDER VALUE",
        f"£{average_order_value:,.2f}"
    )

    e, f = st.columns(2)

    e.metric(
        "UNITS SOLD",
        f"{total_quantity:,.0f}"
    )

    f.metric(
        "REVENUE PER CUSTOMER",
        f"£{revenue_per_customer:,.2f}"
    )


# =========================================================
# 9. HEADER
# =========================================================

st.title("RETAIL SALES INTELLIGENCE")
st.caption(
    "ADVANCED BUSINESS ANALYTICS | SALES | PRODUCTS | CUSTOMERS"
)

st.markdown(
    f"**Reporting period:** {start_date} to {end_date}"
)


# =========================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =========================================================

if page == "Executive Overview":

    st.header("Executive Overview")

    show_kpis()

    st.divider()

    st.subheader("Revenue Performance")

    trend = st.selectbox(
        "Revenue time period",
        ["Monthly", "Weekly", "Daily", "Quarterly", "Yearly"]
    )

    trend_df = filtered.copy()

    if trend == "Daily":
        trend_df["Period"] = (
            trend_df["InvoiceDate"].dt.strftime("%Y-%m-%d")
        )

    elif trend == "Weekly":
        trend_df["Period"] = (
            trend_df["InvoiceDate"].dt.to_period("W").astype(str)
        )

    elif trend == "Monthly":
        trend_df["Period"] = (
            trend_df["InvoiceDate"].dt.to_period("M").astype(str)
        )

    elif trend == "Quarterly":
        trend_df["Period"] = (
            trend_df["InvoiceDate"].dt.to_period("Q").astype(str)
        )

    else:
        trend_df["Period"] = (
            trend_df["InvoiceDate"].dt.year.astype(str)
        )

    trend_data = (
        trend_df.groupby("Period", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Quantity=("Quantity", "sum")
        )
    )

    metric = st.radio(
        "Select metric",
        ["Revenue", "Quantity"],
        horizontal=True
    )

    fig = px.area(
        trend_data,
        x="Period",
        y=metric,
        markers=True,
        color_discrete_sequence=[GREEN],
        title=f"{trend} {metric} Trend"
    )

    fig.update_traces(
        line=dict(width=3),
        fillcolor="rgba(87,214,154,0.15)"
    )

    fig.update_layout(hovermode="x unified")

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Top 10 Countries")

        fig_country = px.bar(
            country_sales.head(10),
            x="Country",
            y="Revenue",
            color="Revenue",
            color_continuous_scale=[
                "#25372D",
                GREEN
            ]
        )

        st.plotly_chart(
            style_chart(fig_country),
            width="stretch"
        )

    with right:

        st.subheader("Order Value Distribution")

        fig_order = px.histogram(
            invoice_sales,
            x="Order_Revenue",
            nbins=35,
            color_discrete_sequence=[GOLD]
        )

        st.plotly_chart(
            style_chart(fig_order),
            width="stretch"
        )

    st.subheader("Top Performing Products")

    fig_products = px.bar(
        product_sales.head(10).sort_values("Revenue"),
        x="Revenue",
        y="Description",
        orientation="h",
        color_discrete_sequence=[GREEN]
    )

    st.plotly_chart(
        style_chart(fig_products, 450),
        width="stretch"
    )


# =========================================================
# PAGE 2: SALES INTELLIGENCE
# =========================================================

elif page == "Sales Intelligence":

    st.header("Sales Intelligence")

    show_kpis()

    st.divider()

    st.subheader("Sales Trend Explorer")

    period = st.selectbox(
        "Choose time frequency",
        ["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"]
    )

    metric = st.selectbox(
        "Choose metric",
        ["Revenue", "Quantity", "Price"]
    )

    sales_df = filtered.copy()

    if period == "Daily":
        sales_df["Period"] = (
            sales_df["InvoiceDate"].dt.strftime("%Y-%m-%d")
        )

    elif period == "Weekly":
        sales_df["Period"] = (
            sales_df["InvoiceDate"].dt.to_period("W").astype(str)
        )

    elif period == "Monthly":
        sales_df["Period"] = (
            sales_df["InvoiceDate"].dt.to_period("M").astype(str)
        )

    elif period == "Quarterly":
        sales_df["Period"] = (
            sales_df["InvoiceDate"].dt.to_period("Q").astype(str)
        )

    else:
        sales_df["Period"] = (
            sales_df["InvoiceDate"].dt.year.astype(str)
        )

    if metric == "Price":
        aggregation = sales_df.groupby(
            "Period", as_index=False
        )["Price"].mean()

        y_column = "Price"

    else:
        aggregation = sales_df.groupby(
            "Period", as_index=False
        )[metric].sum()

        y_column = metric

    fig = px.line(
        aggregation,
        x="Period",
        y=y_column,
        markers=True,
        color_discrete_sequence=[GREEN]
    )

    st.plotly_chart(
        style_chart(fig, 450),
        width="stretch"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Country Revenue Share")

        fig_pie = px.pie(
            country_sales.head(10),
            names="Country",
            values="Revenue",
            hole=0.55,
            color_discrete_sequence=PALETTE
        )

        st.plotly_chart(
            style_chart(fig_pie),
            width="stretch"
        )

    with right:

        st.subheader("Revenue vs Orders by Country")

        fig_scatter = px.scatter(
            country_sales,
            x="Orders",
            y="Revenue",
            size="Revenue",
            hover_name="Country",
            color="Revenue",
            color_continuous_scale=[
                "#25372D",
                GREEN
            ]
        )

        st.plotly_chart(
            style_chart(fig_scatter),
            width="stretch"
        )

    st.subheader("Detailed Sales Data")

    st.dataframe(
        aggregation,
        width="stretch"
    )


# =========================================================
# PAGE 3: PRODUCT INTELLIGENCE
# =========================================================

elif page == "Product Intelligence":

    st.header("Product Intelligence")

    st.metric(
        "Unique Products",
        f"{filtered['Description'].nunique():,}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Top 10 Products")

        fig_top = px.bar(
            product_sales.head(10).sort_values("Revenue"),
            x="Revenue",
            y="Description",
            orientation="h",
            color_discrete_sequence=[GREEN]
        )

        st.plotly_chart(
            style_chart(fig_top, 450),
            width="stretch"
        )

    with right:

        st.subheader("Bottom 10 Products")

        fig_bottom = px.bar(
            product_sales.nsmallest(10, "Revenue").sort_values("Revenue"),
            x="Revenue",
            y="Description",
            orientation="h",
            color_discrete_sequence=[ORANGE]
        )

        st.plotly_chart(
            style_chart(fig_bottom, 450),
            width="stretch"
        )

    st.divider()

    st.subheader("Product Performance Matrix")

    fig_scatter = px.scatter(
        product_sales,
        x="Quantity",
        y="Revenue",
        size="Orders",
        hover_name="Description",
        color="Revenue",
        color_continuous_scale=[
            "#25372D",
            GREEN
        ]
    )

    st.plotly_chart(
        style_chart(fig_scatter, 500),
        width="stretch"
    )

    st.subheader("Product Search")

    search = st.text_input(
        "Search product description"
    )

    product_result = product_sales.copy()

    if search:

        product_result = product_result[
            product_result["Description"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    st.dataframe(
        product_result,
        width="stretch"
    )

    st.download_button(
        "Download Product Report",
        product_result.to_csv(index=False).encode("utf-8"),
        "product_analysis.csv",
        "text/csv"
    )


# =========================================================
# PAGE 4: CUSTOMER INTELLIGENCE
# =========================================================

elif page == "Customer Intelligence":

    st.header("Customer Intelligence")

    customer_df = filtered.dropna(
        subset=["Customer ID"]
    ).copy()

    if customer_df.empty:

        st.warning("No customer information available.")
        st.stop()

    analysis_date = (
        customer_df["InvoiceDate"].max()
        + pd.Timedelta(days=1)
    )

    # RFM CALCULATION

    rfm = (
        customer_df.groupby("Customer ID")
        .agg(
            Recency=(
                "InvoiceDate",
                lambda x: (analysis_date - x.max()).days
            ),
            Frequency=(
                "Invoice",
                "nunique"
            ),
            Monetary=(
                "Revenue",
                "sum"
            )
        )
        .reset_index()
    )

    # RFM SCORES

    rfm["R"] = pd.qcut(
        rfm["Recency"].rank(method="first"),
        5,
        labels=[5, 4, 3, 2, 1]
    ).astype(int)

    rfm["F"] = pd.qcut(
        rfm["Frequency"].rank(method="first"),
        5,
        labels=[1, 2, 3, 4, 5]
    ).astype(int)

    rfm["M"] = pd.qcut(
        rfm["Monetary"].rank(method="first"),
        5,
        labels=[1, 2, 3, 4, 5]
    ).astype(int)

    def segment_customer(row):

        if (
            row["R"] >= 4
            and row["F"] >= 4
            and row["M"] >= 4
        ):
            return "Champions"

        elif row["F"] >= 4 and row["R"] >= 3:
            return "Loyal Customers"

        elif row["R"] <= 2:
            return "At Risk"

        elif row["R"] >= 3 and row["F"] <= 2:
            return "Potential Customers"

        else:
            return "Other Customers"

    rfm["Segment"] = rfm.apply(
        segment_customer,
        axis=1
    )

    # CUSTOMER FILTER

    segments = ["All"] + sorted(
        rfm["Segment"].unique().tolist()
    )

    selected_segment = st.selectbox(
        "Filter Customer Segment",
        segments
    )

    if selected_segment != "All":

        rfm_view = rfm[
            rfm["Segment"] == selected_segment
        ].copy()

    else:

        rfm_view = rfm.copy()

    st.divider()

    a, b, c = st.columns(3)

    a.metric(
        "Total Customers",
        f"{len(rfm_view):,}"
    )

    b.metric(
        "Average Customer Revenue",
        f"£{rfm_view['Monetary'].mean():,.2f}"
    )

    c.metric(
        "Average Orders",
        f"{rfm_view['Frequency'].mean():.2f}"
    )

    st.divider()

    segment_counts = (
        rfm["Segment"]
        .value_counts()
        .rename_axis("Segment")
        .reset_index(name="Customers")
    )

    left, right = st.columns(2)

    with left:

        st.subheader("Customer Segments")

        fig_segment = px.pie(
            segment_counts,
            names="Segment",
            values="Customers",
            hole=0.55,
            color_discrete_sequence=PALETTE
        )

        st.plotly_chart(
            style_chart(fig_segment),
            width="stretch"
        )

    with right:

        st.subheader("Customer Frequency")

        fig_frequency = px.histogram(
            rfm_view,
            x="Frequency",
            nbins=30,
            color_discrete_sequence=[GREEN]
        )

        st.plotly_chart(
            style_chart(fig_frequency),
            width="stretch"
        )

    st.divider()

    st.subheader("Customer Value Matrix")

    fig_customer = px.scatter(
        rfm_view,
        x="Frequency",
        y="Monetary",
        color="Segment",
        size="Monetary",
        hover_data=["Customer ID", "Recency"],
        color_discrete_sequence=PALETTE
    )

    st.plotly_chart(
        style_chart(fig_customer, 500),
        width="stretch"
    )

    st.subheader("RFM Customer Details")

    st.dataframe(
        rfm_view.sort_values(
            "Monetary",
            ascending=False
        ),
        width="stretch"
    )

    st.download_button(
        "Download RFM Customer Report",
        rfm_view.to_csv(index=False).encode("utf-8"),
        "rfm_customer_report.csv",
        "text/csv"
    )


# =========================================================
# PAGE 5: DATA EXPLORER
# =========================================================

elif page == "Data Explorer":

    st.header("Data Explorer")

    st.write(
        "Explore, search and download filtered retail transactions."
    )

    search = st.text_input(
        "Search product description"
    )

    explorer = filtered.copy()

    if search:

        explorer = explorer[
            explorer["Description"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    country_filter = st.selectbox(
        "Select one country for detailed exploration",
        ["All"] + sorted(
            explorer["Country"].dropna().unique().tolist()
        )
    )

    if country_filter != "All":

        explorer = explorer[
            explorer["Country"] == country_filter
        ]

    st.metric(
        "Matching Records",
        f"{len(explorer):,}"
    )

    st.dataframe(
        explorer.head(1000),
        width="stretch",
        height=450
    )

    st.download_button(
        "Download Filtered Dataset",
        explorer.to_csv(index=False).encode("utf-8"),
        "retail_filtered_data.csv",
        "text/csv"
    )


# =========================================================
# 10. FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#A8B3AC;">
        RETAIL SALES INTELLIGENCE PLATFORM
        <br>
        Built using Python | Pandas | Plotly | Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
