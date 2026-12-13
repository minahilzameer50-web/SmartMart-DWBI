CREATE DATABASE IF NOT EXISTS smartmart_snowflake;

USE smartmart_snowflake;

USE smartmart_snowflake;

CREATE TABLE Dim_Category (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(50)
);

INSERT INTO Dim_Category
SELECT DISTINCT category_id, category_name
FROM smartmart_dw.Dim_Product;


CREATE TABLE Dim_Supplier
LIKE smartmart_dw.Dim_Supplier;

INSERT INTO Dim_Supplier
SELECT * FROM smartmart_dw.Dim_Supplier;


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


CREATE TABLE Dim_Date
LIKE smartmart_dw.Dim_Date;

INSERT INTO Dim_Date
SELECT * FROM smartmart_dw.Dim_Date;


CREATE TABLE Dim_Customer
LIKE smartmart_dw.Dim_Customer;

INSERT INTO Dim_Customer
SELECT * FROM smartmart_dw.Dim_Customer;


CREATE TABLE Dim_Store
LIKE smartmart_dw.Dim_Store;

INSERT INTO Dim_Store
SELECT * FROM smartmart_dw.Dim_Store;


CREATE TABLE Dim_Promotion
LIKE smartmart_dw.Dim_Promotion;

INSERT INTO Dim_Promotion
SELECT * FROM smartmart_dw.Dim_Promotion;


CREATE TABLE Fact_Sales
LIKE smartmart_dw.Fact_Sales;

INSERT INTO Fact_Sales
SELECT * FROM smartmart_dw.Fact_Sales;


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


SHOW TABLES;

SELECT 'Fact_Sales' AS Table_Name, COUNT(*) AS Records
FROM Fact_Sales
UNION ALL
SELECT 'Dim_Product', COUNT(*) FROM Dim_Product
UNION ALL
SELECT 'Dim_Category', COUNT(*) FROM Dim_Category
UNION ALL
SELECT 'Dim_Supplier', COUNT(*) FROM Dim_Supplier
UNION ALL
SELECT 'Dim_Date', COUNT(*) FROM Dim_Date
UNION ALL
SELECT 'Dim_Customer', COUNT(*) FROM Dim_Customer
UNION ALL
SELECT 'Dim_Store', COUNT(*) FROM Dim_Store
UNION ALL
SELECT 'Dim_Promotion', COUNT(*) FROM Dim_Promotion;

USE smartmart_snowflake;

SHOW TABLES;

SELECT COUNT(*) AS Total_Categories
FROM Dim_Category;

SELECT
    TABLE_NAME,
    TABLE_ROWS
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'smartmart_snowflake';


USE smartmart_snowflake;

SELECT 'Dim_Category' AS Table_Name, COUNT(*) AS Records
FROM Dim_Category
UNION ALL
SELECT 'Dim_Customer', COUNT(*) FROM Dim_Customer
UNION ALL
SELECT 'Dim_Date', COUNT(*) FROM Dim_Date
UNION ALL
SELECT 'Dim_Product', COUNT(*) FROM Dim_Product
UNION ALL
SELECT 'Dim_Promotion', COUNT(*) FROM Dim_Promotion
UNION ALL
SELECT 'Dim_Store', COUNT(*) FROM Dim_Store
UNION ALL
SELECT 'Dim_Supplier', COUNT(*) FROM Dim_Supplier
UNION ALL
SELECT 'Fact_Sales', COUNT(*) FROM Fact_Sales;

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'smartmart_snowflake'
AND REFERENCED_TABLE_NAME IS NOT NULL;


USE smartmart_snowflake;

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





SELECT
    TABLE_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'smartmart_snowflake'
AND REFERENCED_TABLE_NAME IS NOT NULL;



USE smartmart_snowflake;

SELECT 1;

SHOW CREATE TABLE Fact_Sales;




ALTER TABLE Fact_Sales
ADD CONSTRAINT fk_sf_date
FOREIGN KEY (date_id)
REFERENCES Dim_Date(date_id);