
# SmartMart Supermarket Analytics

## Data Warehouse and Business Intelligence System

SmartMart is a supermarket analytics system developed using
Python, MySQL and Streamlit. The project implements data
warehousing, ETL, OLAP operations and interactive business
intelligence dashboards.

## Technologies Used

- Python
- Pandas and NumPy
- MySQL Server
- MySQL Workbench
- Streamlit
- PyMySQL
- Matplotlib and Seaborn
- Google Colab
- Visual Studio Code

## Dataset

The project uses the Retail Data Warehouse Dataset from Kaggle.

- Original CSV files: 12
- Total source records: 1,591,380
- Sales records: 600,000
- Products: 10,000
- Registered customers: 50,000
- Stores: 100
- Suppliers: 200

Dataset source:
https://www.kaggle.com/datasets/datarspectrum/retail-data-warehouse-12-table-1m-rows-dataset

## Project Features

- Data extraction, cleaning and transformation
- ETL pipeline
- MySQL Data Warehouse
- Fact and Dimension tables
- Star Schema
- Snowflake Schema design
- Entity Relationship Diagram
- OLAP Cube
- Roll-up, Drill-down, Slice, Dice and Pivot
- Sales and revenue analysis
- Product and customer analysis
- Estimated profit analysis
- Simulated inventory management
- Supplier and purchase analysis
- Interactive Streamlit dashboard
- Data quality assessment
- Downloadable business reports

## Project Structure

- app.py - Streamlit dashboard
- requirements.txt - Python dependencies
- Notebook/ - Python ETL and OLAP notebook
- sql/ - MySQL database scripts
- diagrams/ - Database schema diagrams
- report/ - Project documentation, if included
- .streamlit/ - Dashboard configuration

## Installation

Install the required Python libraries:

    python -m pip install -r requirements.txt

Configure the MySQL database using the SQL scripts
and import the exported warehouse CSV files.

Update local CSV paths in the SQL script before importing.
Generate the warehouse CSV files using the Colab notebook.

## Run the Application

    python -m streamlit run app.py

Open the application in your browser:

    http://localhost:8501

Enter your local MySQL password in the dashboard sidebar.

## Business Results

- Gross Revenue: 3,827,746,136
- Estimated Net Revenue: 2,910,769,551.38
- Estimated Profit: 535,152,688.36
- Orders with Items: 259,233
- Purchasing Customers: 49,751
- Units Sold: 1,500,518
- Estimated Profit Margin: 18.39%

## Limitations

Purchase costs, inventory quantities and purchase records
were simulated to supplement missing dataset attributes.

Profit figures are estimates rather than actual financial
results. Dataset currency is unverified. Discount values
are assumed to represent percentages.

Data quality anomalies were identified and flagged.

The Snowflake diagram is complete, while final verification
of its database foreign key constraints remains pending.

## Conclusion

SmartMart demonstrates the implementation of data warehousing
and business intelligence techniques for supermarket analytics
and business decision support.

## Project Type

Academic Semester Project
