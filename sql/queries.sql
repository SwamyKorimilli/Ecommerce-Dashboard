-- ============================================================================
-- E-COMMERCE ANALYTICS: SQL QUERIES
-- ============================================================================
-- This file contains all SQL queries for business analysis
-- Run these queries in your SQL client after loading data with 02_load_to_sql.py
-- ============================================================================


-- ============================================================================
-- 1. REVENUE ANALYSIS
-- ============================================================================

-- Query 1.1: Monthly Revenue Trend
-- Shows revenue by month for trend analysis
SELECT 
    year,
    month,
    COUNT(DISTINCT invoiceno) as total_transactions,
    COUNT(DISTINCT customerid) as unique_customers,
    SUM(quantity) as total_quantity,
    SUM(total_price) as total_revenue,
    ROUND(AVG(total_price), 2) as avg_transaction_value,
    ROUND(SUM(total_price) / COUNT(DISTINCT invoiceno), 2) as avg_order_value
FROM sales
GROUP BY year, month
ORDER BY year, month
LIMIT 50;  -- Shows last ~4 months


-- Query 1.2: Quarterly Revenue Comparison
-- Compare revenue across quarters
SELECT 
    year,
    quarter,
    COUNT(DISTINCT invoiceno) as total_orders,
    COUNT(DISTINCT customerid) as unique_customers,
    SUM(quantity) as total_items_sold,
    ROUND(SUM(total_price), 2) as total_revenue,
    ROUND(AVG(total_price), 2) as avg_order_value
FROM sales
WHERE year IS NOT NULL AND quarter IS NOT NULL
GROUP BY year, quarter
ORDER BY year, quarter;


-- Query 1.3: Year-over-Year Revenue Comparison
-- Compare revenue across different time periods
SELECT 
    year,
    COUNT(DISTINCT invoiceno) as orders,
    COUNT(DISTINCT customerid) as customers,
    SUM(quantity) as units_sold,
    ROUND(SUM(total_price), 2) as revenue,
    ROUND(SUM(total_price) / COUNT(DISTINCT customerid), 2) as revenue_per_customer
FROM sales
GROUP BY year
ORDER BY year DESC;


-- ============================================================================
-- 2. PRODUCT ANALYSIS
-- ============================================================================

-- Query 2.1: Top 20 Products by Revenue
-- Identifies which products generate the most revenue
SELECT 
    stockcode,
    description,
    COUNT(*) as transaction_count,
    SUM(quantity) as total_quantity_sold,
    ROUND(AVG(unitprice), 2) as avg_unit_price,
    ROUND(SUM(total_price), 2) as total_revenue,
    ROUND(SUM(total_price) / SUM(quantity), 2) as revenue_per_unit
FROM sales
WHERE description IS NOT NULL AND description != 'Unknown'
GROUP BY stockcode, description
ORDER BY total_revenue DESC
LIMIT 20;


-- Query 2.2: Top 20 Products by Quantity Sold
-- Shows most popular products by volume
SELECT 
    stockcode,
    description,
    SUM(quantity) as total_quantity,
    COUNT(DISTINCT customerid) as unique_customers,
    ROUND(AVG(unitprice), 2) as avg_price,
    COUNT(*) as purchase_frequency,
    ROUND(SUM(total_price), 2) as total_revenue
FROM sales
WHERE description IS NOT NULL AND description != 'Unknown'
GROUP BY stockcode, description
ORDER BY total_quantity DESC
LIMIT 20;


-- Query 2.3: Product Performance Matrix (Revenue vs Volume)
-- Segment products by performance
SELECT 
    stockcode,
    description,
    ROUND(SUM(total_price), 2) as revenue,
    SUM(quantity) as volume,
    ROUND(AVG(unitprice), 2) as avg_price,
    CASE 
        WHEN SUM(total_price) > (SELECT AVG(revenue) FROM (
            SELECT SUM(total_price) as revenue FROM sales GROUP BY stockcode
        )) 
        AND SUM(quantity) > (SELECT AVG(quantity) FROM (
            SELECT SUM(quantity) as quantity FROM sales GROUP BY stockcode
        ))
        THEN 'Star'
        WHEN SUM(total_price) > (SELECT AVG(revenue) FROM (
            SELECT SUM(total_price) as revenue FROM sales GROUP BY stockcode
        ))
        THEN 'Cash Cow'
        WHEN SUM(quantity) > (SELECT AVG(quantity) FROM (
            SELECT SUM(quantity) as quantity FROM sales GROUP BY stockcode
        ))
        THEN 'Volume Driver'
        ELSE 'Underperformer'
    END as product_category
FROM sales
WHERE description IS NOT NULL AND description != 'Unknown'
GROUP BY stockcode, description
ORDER BY revenue DESC
LIMIT 30;


-- ============================================================================
-- 3. CUSTOMER ANALYSIS
-- ============================================================================

-- Query 3.1: Top 30 Most Valuable Customers
-- Identifies customers who generate the most revenue
SELECT 
    customerid,
    COUNT(DISTINCT invoiceno) as total_orders,
    SUM(quantity) as total_items,
    ROUND(SUM(total_price), 2) as total_spent,
    ROUND(AVG(total_price), 2) as avg_order_value,
    COUNT(DISTINCT country) as countries_purchased,
    MIN(invoicedate) as first_purchase_date,
    MAX(invoicedate) as last_purchase_date,
    ROUND(
        (julianday(MAX(invoicedate)) - julianday(MIN(invoicedate))) / 30.0, 1
    ) as customer_lifetime_months
FROM sales
WHERE customerid IS NOT NULL AND customerid != ''
GROUP BY customerid
HAVING total_orders >= 5  -- At least 5 orders
ORDER BY total_spent DESC
LIMIT 30;


-- Query 3.2: Repeat Customer Analysis
-- Identify repeat vs one-time customers
SELECT 
    CASE 
        WHEN order_count = 1 THEN 'One-Time Buyer'
        WHEN order_count BETWEEN 2 AND 5 THEN 'Regular (2-5 orders)'
        WHEN order_count BETWEEN 6 AND 10 THEN 'Loyal (6-10 orders)'
        ELSE 'Very Loyal (10+ orders)'
    END as customer_segment,
    COUNT(DISTINCT customerid) as customer_count,
    ROUND(COUNT(DISTINCT customerid) * 100.0 / 
        (SELECT COUNT(DISTINCT customerid) FROM sales WHERE customerid != ''), 2) as percentage,
    SUM(total_revenue) as segment_revenue,
    ROUND(AVG(total_revenue), 2) as avg_revenue_per_customer,
    ROUND(AVG(order_count), 1) as avg_orders
FROM (
    SELECT 
        customerid,
        COUNT(DISTINCT invoiceno) as order_count,
        SUM(total_price) as total_revenue
    FROM sales
    WHERE customerid IS NOT NULL AND customerid != ''
    GROUP BY customerid
)
GROUP BY customer_segment
ORDER BY 
    CASE 
        WHEN customer_segment = 'One-Time Buyer' THEN 1
        WHEN customer_segment = 'Regular (2-5 orders)' THEN 2
        WHEN customer_segment = 'Loyal (6-10 orders)' THEN 3
        ELSE 4
    END;


-- Query 3.3: Customer Acquisition Trend
-- Track when customers were acquired
SELECT 
    year,
    month,
    COUNT(DISTINCT customerid) as new_customers,
    ROUND(SUM(total_price), 2) as revenue_from_new_customers,
    ROUND(SUM(total_price) / COUNT(DISTINCT customerid), 2) as avg_value_per_new_customer
FROM (
    SELECT 
        s.customerid,
        s.year,
        s.month,
        s.total_price,
        ROW_NUMBER() OVER (PARTITION BY s.customerid ORDER BY s.invoicedate) as first_purchase
    FROM sales s
)
WHERE first_purchase = 1
GROUP BY year, month
ORDER BY year, month;


-- ============================================================================
-- 4. GEOGRAPHIC ANALYSIS
-- ============================================================================

-- Query 4.1: Top 20 Countries by Revenue
-- Identify highest-performing regions
SELECT 
    country,
    COUNT(DISTINCT customerid) as unique_customers,
    COUNT(DISTINCT invoiceno) as total_orders,
    SUM(quantity) as total_items,
    ROUND(SUM(total_price), 2) as total_revenue,
    ROUND(AVG(total_price), 2) as avg_order_value,
    ROUND(SUM(total_price) / COUNT(DISTINCT customerid), 2) as revenue_per_customer
FROM sales
WHERE country IS NOT NULL AND country != 'Unknown'
GROUP BY country
ORDER BY total_revenue DESC
LIMIT 20;


-- Query 4.2: Revenue Concentration (Top Countries)
-- Understand revenue concentration
SELECT 
    country,
    ROUND(SUM(total_price), 2) as revenue,
    ROUND(
        SUM(total_price) * 100.0 / 
        (SELECT SUM(total_price) FROM sales), 2
    ) as revenue_percentage,
    SUM(ROUND(
        SUM(total_price) * 100.0 / 
        (SELECT SUM(total_price) FROM sales), 2
    )) OVER (ORDER BY SUM(total_price) DESC) as cumulative_percentage
FROM sales
GROUP BY country
ORDER BY revenue DESC
LIMIT 15;


-- Query 4.3: Regional Growth (Month-over-Month)
-- Track growth in top regions
SELECT 
    country,
    year,
    month,
    SUM(quantity) as quantity,
    ROUND(SUM(total_price), 2) as revenue,
    COUNT(DISTINCT customerid) as customers
FROM sales
WHERE country IN (
    SELECT country 
    FROM sales 
    GROUP BY country 
    ORDER BY SUM(total_price) DESC 
    LIMIT 10
)
ORDER BY country, year, month;


-- ============================================================================
-- 5. CUSTOMER VALUE ANALYSIS (RFM)
-- ============================================================================

-- Query 5.1: RFM Segmentation
-- Recency, Frequency, Monetary analysis for customer segmentation
SELECT 
    customerid,
    ROUND(
        (julianday('2011-12-31') - julianday(MAX(invoicedate))), 0
    ) as recency_days,
    COUNT(DISTINCT invoiceno) as frequency,
    ROUND(SUM(total_price), 2) as monetary,
    CASE 
        WHEN ROUND(
            (julianday('2011-12-31') - julianday(MAX(invoicedate))), 0
        ) <= 30 THEN 'High'
        WHEN ROUND(
            (julianday('2011-12-31') - julianday(MAX(invoicedate))), 0
        ) <= 60 THEN 'Medium'
        ELSE 'Low'
    END as recency_score,
    CASE 
        WHEN COUNT(DISTINCT invoiceno) >= 10 THEN 'High'
        WHEN COUNT(DISTINCT invoiceno) >= 5 THEN 'Medium'
        ELSE 'Low'
    END as frequency_score,
    CASE 
        WHEN SUM(total_price) >= 500 THEN 'High'
        WHEN SUM(total_price) >= 200 THEN 'Medium'
        ELSE 'Low'
    END as monetary_score
FROM sales
WHERE customerid IS NOT NULL AND customerid != ''
GROUP BY customerid
ORDER BY monetary DESC
LIMIT 50;


-- ============================================================================
-- 6. TRANSACTION ANALYSIS
-- ============================================================================

-- Query 6.1: Average Order Value Trend
-- Track AOV changes over time
SELECT 
    year,
    month,
    COUNT(DISTINCT invoiceno) as orders,
    ROUND(SUM(total_price) / COUNT(DISTINCT invoiceno), 2) as avg_order_value,
    ROUND(SUM(total_price), 2) as total_revenue,
    SUM(quantity) as total_units
FROM sales
GROUP BY year, month
ORDER BY year DESC, month DESC;


-- Query 6.2: Order Size Distribution
-- Understand typical order sizes
SELECT 
    CASE 
        WHEN total_invoice_value < 50 THEN 'Small (<£50)'
        WHEN total_invoice_value < 100 THEN 'Medium (£50-100)'
        WHEN total_invoice_value < 250 THEN 'Large (£100-250)'
        ELSE 'Very Large (£250+)'
    END as order_size,
    COUNT(*) as order_count,
    ROUND(COUNT(*) * 100.0 / 
        (SELECT COUNT(DISTINCT invoiceno) FROM sales), 2) as percentage,
    ROUND(AVG(total_invoice_value), 2) as avg_value
FROM (
    SELECT 
        invoiceno,
        SUM(total_price) as total_invoice_value
    FROM sales
    GROUP BY invoiceno
)
GROUP BY order_size
ORDER BY 
    CASE 
        WHEN order_size = 'Small (<£50)' THEN 1
        WHEN order_size = 'Medium (£50-100)' THEN 2
        WHEN order_size = 'Large (£100-250)' THEN 3
        ELSE 4
    END;


-- Query 6.3: Day-of-Week Analysis
-- Identify busiest days
SELECT 
    CASE 
        WHEN weekday = 'Monday' THEN 1
        WHEN weekday = 'Tuesday' THEN 2
        WHEN weekday = 'Wednesday' THEN 3
        WHEN weekday = 'Thursday' THEN 4
        WHEN weekday = 'Friday' THEN 5
        WHEN weekday = 'Saturday' THEN 6
        ELSE 7
    END as day_order,
    weekday,
    COUNT(DISTINCT invoiceno) as orders,
    SUM(quantity) as units_sold,
    ROUND(SUM(total_price), 2) as revenue,
    ROUND(SUM(total_price) / COUNT(DISTINCT invoiceno), 2) as avg_order_value
FROM sales
WHERE weekday IS NOT NULL AND weekday != 'Unknown'
GROUP BY weekday
ORDER BY day_order;


-- ============================================================================
-- 7. SUMMARY STATISTICS
-- ============================================================================

-- Query 7.1: Overall Business Metrics
-- High-level KPIs
SELECT 
    COUNT(DISTINCT invoiceno) as total_orders,
    COUNT(DISTINCT customerid) as total_customers,
    COUNT(DISTINCT stockcode) as total_products,
    COUNT(DISTINCT country) as total_countries,
    SUM(quantity) as total_units_sold,
    ROUND(SUM(total_price), 2) as total_revenue,
    ROUND(SUM(total_price) / COUNT(DISTINCT invoiceno), 2) as avg_order_value,
    ROUND(SUM(total_price) / COUNT(DISTINCT customerid), 2) as avg_revenue_per_customer,
    ROUND(AVG(unitprice), 2) as avg_unit_price,
    MIN(invoicedate) as first_transaction_date,
    MAX(invoicedate) as last_transaction_date
FROM sales;


-- Query 7.2: Data Quality Metrics
-- Check data completeness
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN customerid IS NOT NULL AND customerid != '' THEN 1 ELSE 0 END) as records_with_customer,
    SUM(CASE WHEN description IS NOT NULL AND description != '' AND description != 'Unknown' THEN 1 ELSE 0 END) as records_with_description,
    SUM(CASE WHEN quantity > 0 THEN 1 ELSE 0 END) as records_with_positive_quantity,
    SUM(CASE WHEN unitprice > 0 THEN 1 ELSE 0 END) as records_with_positive_price,
    SUM(CASE WHEN invoicedate IS NOT NULL THEN 1 ELSE 0 END) as records_with_date,
    ROUND(
        (SUM(CASE WHEN customerid IS NOT NULL AND customerid != '' AND 
            description IS NOT NULL AND description != '' AND description != 'Unknown' AND 
            quantity > 0 AND unitprice > 0 AND invoicedate IS NOT NULL THEN 1 ELSE 0 END) * 100.0 
        / COUNT(*)), 2
    ) as data_quality_percentage
FROM sales;


-- ============================================================================
-- INSTRUCTIONS FOR USE
-- ============================================================================
-- 1. Copy each query one at a time
-- 2. Paste into your SQL client
-- 3. Execute and review results
-- 4. Use results to answer business questions
-- 5. Export results as CSV for reporting
--
-- Database: SQLite (ecommerce_database.db)
-- Main Table: sales
--
-- Feel free to modify queries to answer specific business questions!
-- ============================================================================
