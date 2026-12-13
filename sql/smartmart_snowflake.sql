-- SmartMart Supermarket
-- Snowflake Schema Implementation

CREATE DATABASE IF NOT EXISTS smartmart_snowflake;

USE smartmart_snowflake;

-- Category Dimension
CREATE TABLE Dim_Category (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(50)
);

INSERT INTO Dim_Category
SELECT DISTINCT category_id, category_name
FROM smartmart_dw.Dim_Product;

-- Supplier Dimension
CREATE TABLE Dim_Supplier
LIKE smartmart_dw.Dim_Supplier;

INSERT INTO Dim_Supplier
SELECT * FROM smartmart_dw.Dim_Supplier;

-- Normalized Product Dimension
CREATE TABLE Dim_Product (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100),
    category_id INT,
    supplier_id INT,
    catalog_price INT,
    FOREIGN KEY (category_id)
        REFERENCES Dim_Category(category_id),
    FOREIGN KEY (supplier_id)
        REFERENCES Dim_Supplier(supplier_id)
);

INSERT INTO Dim_Product
SELECT product_id, product_name,
       category_id, supplier_id, catalog_price
FROM smartmart_dw.Dim_Product;

-- Date Dimension
CREATE TABLE Dim_Date
LIKE smartmart_dw.Dim_Date;

INSERT INTO Dim_Date
SELECT * FROM smartmart_dw.Dim_Date;

-- Customer Dimension
CREATE TABLE Dim_Customer
LIKE smartmart_dw.Dim_Customer;

INSERT INTO Dim_Customer
SELECT * FROM smartmart_dw.Dim_Customer;

-- Store Dimension
CREATE TABLE Dim_Store
LIKE smartmart_dw.Dim_Store;

INSERT INTO Dim_Store
SELECT * FROM smartmart_dw.Dim_Store;

-- Promotion Dimension
CREATE TABLE Dim_Promotion
LIKE smartmart_dw.Dim_Promotion;

INSERT INTO Dim_Promotion
SELECT * FROM smartmart_dw.Dim_Promotion;

-- Fact Sales
CREATE TABLE Fact_Sales
LIKE smartmart_dw.Fact_Sales;

INSERT INTO Fact_Sales
SELECT * FROM smartmart_dw.Fact_Sales;

-- Intended Foreign Key Relationships
-- Final execution requires verification.

ALTER TABLE Fact_Sales

ADD CONSTRAINT fk_sf_date
FOREIGN KEY (date_id)
REFERENCES Dim_Date(date_id),

ADD CONSTRAINT fk_sf_product
FOREIGN KEY (product_id)
REFERENCES Dim_Product(product_id),

ADD CONSTRAINT fk_sf_customer
FOREIGN KEY (customer_id)
REFERENCES Dim_Customer(customer_id),

ADD CONSTRAINT fk_sf_store
FOREIGN KEY (store_id)
REFERENCES Dim_Store(store_id),

ADD CONSTRAINT fk_sf_promotion
FOREIGN KEY (promotion_id)
REFERENCES Dim_Promotion(promotion_id);

-- Verification
SHOW TABLES;

SELECT COUNT(*) AS Total_Sales
FROM Fact_Sales;

-- Snowflake Analytical Query
SELECT
    c.category_name,
    s.country AS supplier_country,
    SUM(f.total_sales) AS Revenue,
    ROUND(SUM(f.estimated_profit), 2)
        AS Estimated_Profit
FROM Fact_Sales f
JOIN Dim_Product p
    ON f.product_id = p.product_id
JOIN Dim_Category c
    ON p.category_id = c.category_id
JOIN Dim_Supplier s
    ON p.supplier_id = s.supplier_id
GROUP BY c.category_name, s.country
ORDER BY Revenue DESC;