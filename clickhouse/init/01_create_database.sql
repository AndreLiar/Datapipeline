-- Create analytics database
CREATE DATABASE IF NOT EXISTS analytics;

-- Create raw data schemas
CREATE DATABASE IF NOT EXISTS raw_data;
CREATE DATABASE IF NOT EXISTS staging;

-- Use analytics database
USE analytics;

-- Create sample tables for data warehouse operations
CREATE TABLE IF NOT EXISTS analytics.customers_fact (
    customer_id String,
    company_name String,
    contact_name String,
    country String,
    city String,
    total_orders UInt32,
    total_revenue Decimal(10,2),
    first_order_date Date,
    last_order_date Date,
    customer_segment String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (country, city, customer_id);

CREATE TABLE IF NOT EXISTS analytics.sales_fact (
    order_id String,
    customer_id String,
    product_id String,
    product_name String,
    category String,
    quantity UInt32,
    unit_price Decimal(10,2),
    discount Decimal(5,2),
    total_amount Decimal(10,2),
    order_date Date,
    ship_date Date,
    country String,
    city String,
    year UInt16,
    month UInt8,
    quarter UInt8,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY (year, month)
ORDER BY (order_date, country, customer_id, product_id);

-- Create raw data staging tables
CREATE TABLE IF NOT EXISTS raw_data.orders_raw (
    orderid String,
    customerid String,
    employeeid String,
    orderdate String,
    requireddate String,
    shippeddate String,
    shipvia String,
    freight String,
    shipname String,
    shipaddress String,
    shipcity String,
    shipregion String,
    shippostalcode String,
    shipcountry String,
    imported_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY imported_at;

CREATE TABLE IF NOT EXISTS raw_data.customers_raw (
    customerid String,
    companyname String,
    contactname String,
    contacttitle String,
    address String,
    city String,
    region String,
    postalcode String,
    country String,
    phone String,
    fax String,
    imported_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY imported_at;