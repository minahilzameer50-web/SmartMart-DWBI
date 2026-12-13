
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="SmartMart Analytics",
    page_icon="🛒",
    layout="wide"
)

DATA = Path(__file__).resolve().parent / "data"

@st.cache_data
def load_data():
    return {
        name: pd.read_csv(DATA / f"{name}.csv")
        for name in [
            "sales_summary", "kpis", "inventory",
            "products", "suppliers", "quality"
        ]
    }

try:
    data = load_data()
except FileNotFoundError:
    st.error("Dashboard data files are missing.")
    st.stop()

sales = data["sales_summary"]
kpi = data["kpis"].iloc[0]
inventory = data["inventory"]
products = data["products"]
suppliers = data["suppliers"]
quality = data["quality"].iloc[0]

st.markdown("""
<style>
[data-testid="stMetric"] {
    background: #eef5f3;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #d5e5df;
}
.block-container {
    padding-top: 2rem;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🛒 SmartMart")
st.sidebar.caption("Business Intelligence System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Sales Analytics",
        "Products",
        "Inventory",
        "Suppliers",
        "OLAP Analysis",
        "Data Quality"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("Sales Filters")

years = st.sidebar.multiselect(
    "Year",
    sorted(sales["year"].unique())
)

cities = st.sidebar.multiselect(
    "City",
    sorted(sales["store_city"].unique())
)

categories = st.sidebar.multiselect(
    "Category",
    sorted(sales["category_name"].unique())
)

filtered = sales.copy()

if years:
    filtered = filtered[filtered["year"].isin(years)]

if cities:
    filtered = filtered[filtered["store_city"].isin(cities)]

if categories:
    filtered = filtered[
        filtered["category_name"].isin(categories)
    ]

st.title("SmartMart | Supermarket Analytics")

st.caption(
    "Data Warehouse & Business Intelligence | "
    "Python + MySQL + Streamlit"
)

st.info(
    "Online dashboard uses summarized MySQL warehouse data. "
    "Profit, purchase and inventory values are estimated "
    "or simulated. Dataset currency is unverified. "
    "2024 contains partial data."
)

def download_report(df, name):
    st.download_button(
        "Download Report",
        df.to_csv(index=False).encode("utf-8"),
        file_name=f"{name}.csv",
        mime="text/csv"
    )

def chart(fig):
    st.plotly_chart(fig, use_container_width=True)

# OVERVIEW
if page == "Overview":

    st.header("Executive Overview")

    revenue = filtered["gross_sales"].sum()
    net = filtered["net_sales"].sum()
    profit = filtered["estimated_profit"].sum()
    units = filtered["units_sold"].sum()

    margin = profit / net * 100 if net != 0 else 0

    a, b, c = st.columns(3)

    a.metric("Gross Revenue", f"{revenue:,.0f}")
    b.metric("Estimated Profit", f"{profit:,.2f}")
    c.metric("Units Sold", f"{units:,.0f}")

    a, b, c = st.columns(3)

    a.metric(
        "Overall Orders",
        f"{kpi['total_orders']:,.0f}"
    )

    b.metric(
        "Overall Customers",
        f"{kpi['total_customers']:,.0f}"
    )

    c.metric("Estimated Margin", f"{margin:.2f}%")

    st.caption(
        "Overall orders and customers are unfiltered totals."
    )

    monthly = filtered.groupby(
        ["year", "month"], as_index=False
    )["gross_sales"].sum()

    monthly["date"] = pd.to_datetime(
        monthly[["year", "month"]].assign(day=1)
    )

    chart(px.line(
        monthly,
        x="date",
        y="gross_sales",
        markers=True,
        title="Monthly Revenue Trend"
    ))

    city_sales = filtered.groupby(
        "store_city", as_index=False
    )["gross_sales"].sum()

    annual = filtered.groupby(
        "year", as_index=False
    )[[
        "net_sales",
        "estimated_cost",
        "estimated_profit"
    ]].sum()

    left, right = st.columns(2)

    with left:
        chart(px.bar(
            city_sales,
            x="store_city",
            y="gross_sales",
            color="store_city",
            title="City-wise Sales"
        ))

    with right:
        chart(px.bar(
            annual,
            x="year",
            y=[
                "net_sales",
                "estimated_cost",
                "estimated_profit"
            ],
            barmode="group",
            title="Estimated Financial Performance"
        ))

    download_report(filtered, "sales_summary")

# SALES
elif page == "Sales Analytics":

    st.header("Sales Performance")

    annual = filtered.groupby(
        "year", as_index=False
    )["gross_sales"].sum()

    chart(px.bar(
        annual,
        x="year",
        y="gross_sales",
        color="gross_sales",
        title="Annual Sales"
    ))

    monthly = filtered.groupby(
        ["year", "month"], as_index=False
    )["gross_sales"].sum()

    monthly["date"] = pd.to_datetime(
        monthly[["year", "month"]].assign(day=1)
    )

    chart(px.line(
        monthly,
        x="date",
        y="gross_sales",
        markers=True,
        title="Monthly Sales Trend"
    ))

    category_sales = filtered.groupby(
        "category_name", as_index=False
    )["gross_sales"].sum().sort_values(
        "gross_sales", ascending=False
    )

    chart(px.bar(
        category_sales.head(10),
        x="gross_sales",
        y="category_name",
        orientation="h",
        title="Top 10 Categories"
    ))

    st.dataframe(
        category_sales,
        use_container_width=True
    )

    download_report(category_sales, "category_sales")

# PRODUCTS
elif page == "Products":

    st.header("Product Analytics")
    st.caption("Overall results; sales filters do not apply.")

    chart(px.bar(
        products,
        x="product_name",
        y="revenue",
        color="revenue",
        title="Top 10 Products by Revenue"
    ))

    st.dataframe(products, use_container_width=True)

    download_report(products, "top_products")

# INVENTORY
elif page == "Inventory":

    st.header("Simulated Inventory Management")
    st.caption("Overall simulated inventory snapshot.")

    total = inventory["inventory_records"].sum()

    low = inventory.loc[
        inventory["stock_status"] == "Low Stock",
        "inventory_records"
    ].sum()

    out = inventory.loc[
        inventory["stock_status"] == "Out of Stock",
        "inventory_records"
    ].sum()

    a, b, c = st.columns(3)

    a.metric("Inventory Records", f"{total:,.0f}")
    b.metric("Low Stock", f"{low:,.0f}")
    c.metric("Out of Stock", f"{out:,.0f}")

    chart(px.pie(
        inventory,
        names="stock_status",
        values="inventory_records",
        hole=0.45,
        title="Inventory Status",
        color="stock_status",
        color_discrete_map={
            "In Stock": "#168779",
            "Low Stock": "#f59e0b",
            "Out of Stock": "#dc2626"
        }
    ))

    st.dataframe(inventory, use_container_width=True)

    download_report(inventory, "inventory_report")

# SUPPLIERS
elif page == "Suppliers":

    st.header("Simulated Supplier and Purchase Analytics")
    st.caption("Overall purchase results; sales filters do not apply.")

    top = suppliers.nlargest(
        10, "purchased_units"
    ).copy()

    top["supplier_id"] = (
        top["supplier_id"].astype(str)
    )

    chart(px.bar(
        top,
        x="supplier_id",
        y="purchased_units",
        color="country",
        title="Top 10 Suppliers by Purchased Units"
    ))

    country = suppliers.groupby(
        "country", as_index=False
    )["purchase_cost"].sum()

    chart(px.pie(
        country,
        names="country",
        values="purchase_cost",
        title="Estimated Purchase Cost by Country"
    ))

    st.dataframe(suppliers, use_container_width=True)

    download_report(suppliers, "supplier_report")

# OLAP
elif page == "OLAP Analysis":

    st.header("Multidimensional OLAP Analysis")

    operation = st.selectbox(
        "OLAP Operation",
        [
            "Cube",
            "Roll-up",
            "Drill-down",
            "Slice",
            "Dice",
            "Pivot"
        ]
    )

    measure = st.selectbox(
        "Measure",
        [
            "gross_sales",
            "net_sales",
            "estimated_profit",
            "estimated_cost",
            "units_sold"
        ]
    )

    if operation == "Cube":

        result = filtered.groupby(
            ["year", "category_name", "store_city"],
            as_index=False
        )[measure].sum()

    elif operation == "Roll-up":

        result = filtered.groupby(
            "year", as_index=False
        )[measure].sum()

    elif operation == "Drill-down":

        result = filtered.groupby(
            ["year", "quarter", "month"],
            as_index=False
        )[measure].sum()

    elif operation == "Slice":

        year = st.selectbox(
            "Select Year",
            sorted(sales["year"].unique())
        )

        result = filtered[
            filtered["year"] == year
        ].groupby(
            "category_name", as_index=False
        )[measure].sum()

    elif operation == "Dice":

        year = st.selectbox(
            "Year",
            sorted(sales["year"].unique())
        )

        city = st.selectbox(
            "City",
            sorted(sales["store_city"].unique())
        )

        category = st.selectbox(
            "Category",
            sorted(sales["category_name"].unique())
        )

        result = filtered[
            (filtered["year"] == year) &
            (filtered["store_city"] == city) &
            (filtered["category_name"] == category)
        ]

    else:

        result = pd.pivot_table(
            filtered,
            values=measure,
            index="category_name",
            columns="store_city",
            aggfunc="sum",
            fill_value=0
        ).reset_index()

    st.dataframe(result, use_container_width=True)

    download_report(
        result,
        f"olap_{operation.lower()}"
    )

# DATA QUALITY
elif page == "Data Quality":

    st.header("Data Quality Assessment")
    st.caption("Overall warehouse validation results.")

    a, b, c = st.columns(3)

    a.metric(
        "Sales Records",
        f"{quality['total_records']:,.0f}"
    )

    b.metric(
        "Refund Anomalies",
        f"{quality['refund_anomalies']:,.0f}"
    )

    c.metric(
        "Signup Anomalies",
        f"{quality['signup_anomalies']:,.0f}"
    )

    st.warning(
        "Inconsistent records were flagged and retained "
        "to preserve the original dataset."
    )

    st.dataframe(
        data["quality"],
        use_container_width=True
    )

st.divider()

st.caption(
    "SmartMart | Academic Data Warehouse & "
    "Business Intelligence Project"
)
