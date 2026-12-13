import pandas as pd
import pymysql
import os
from getpass import getpass

os.makedirs("data", exist_ok=True)

connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password=getpass("MySQL Password: "),
    database="smartmart_dw"
)

queries = {
    "sales_summary": """
        SELECT
            d.year,
            d.month,
            d.quarter,
            s.store_city,
            p.category_name,
            SUM(f.total_sales) AS gross_sales,
            SUM(f.net_sales) AS net_sales,
            SUM(f.estimated_profit) AS estimated_profit,
            SUM(f.estimated_total_cost) AS estimated_cost,
            SUM(f.quantity) AS units_sold
        FROM fact_sales f
        JOIN dim_date d ON f.date_id = d.date_id
        JOIN dim_store s ON f.store_id = s.store_id
        JOIN dim_product p ON f.product_id = p.product_id
        GROUP BY d.year, d.month, d.quarter,
                 s.store_city, p.category_name
    """,

    "kpis": """
        SELECT
            SUM(total_sales) AS gross_revenue,
            SUM(net_sales) AS net_revenue,
            SUM(estimated_profit) AS estimated_profit,
            COUNT(DISTINCT order_id) AS total_orders,
            COUNT(DISTINCT customer_id) AS total_customers,
            SUM(quantity) AS units_sold
        FROM fact_sales
    """,

    "inventory": """
        SELECT stock_status,
               COUNT(*) AS inventory_records,
               SUM(stock_quantity) AS total_stock
        FROM fact_inventory
        GROUP BY stock_status
    """,

    "products": """
        SELECT p.product_name,
               SUM(f.total_sales) AS revenue,
               SUM(f.quantity) AS units_sold
        FROM fact_sales f
        JOIN dim_product p ON f.product_id = p.product_id
        GROUP BY p.product_name
        ORDER BY revenue DESC
        LIMIT 10
    """,

    "suppliers": """
        SELECT s.supplier_id, s.country,
               SUM(p.purchase_quantity) AS purchased_units,
               SUM(p.total_purchase_cost) AS purchase_cost
        FROM fact_purchases p
        JOIN dim_supplier s ON p.supplier_id = s.supplier_id
        GROUP BY s.supplier_id, s.country
    """,

    "quality": """
        SELECT
            COUNT(*) AS total_records,
            SUM(refund_anomaly) AS refund_anomalies,
            SUM(signup_anomaly) AS signup_anomalies
        FROM fact_sales
    """
}

try:
    for name, query in queries.items():
        df = pd.read_sql(query, connection)
        df.to_csv(f"data/{name}.csv", index=False)
        print(f"{name}.csv exported: {len(df)} records")
finally:
    connection.close()

print("Cloud data export completed!")