-- =============================================================
--  PIZZA SALES ANALYSIS — SQL QUERIES
--  Database: SQL Server (T-SQL syntax)
--  Data: pizza_sales table | Year: 2015 | Rows: 48,620
-- =============================================================
--
-- HOW TO READ THIS FILE
-- ----------------------
-- Lines starting with "--" are COMMENTS. SQL ignores them.
-- Comments explain WHAT a query does and WHY.
-- Each section has a heading, the query, and the expected output.
--
-- WHAT IS SQL?
-- SQL (Structured Query Language) is how you ask questions
-- to a database. Think of your data as a giant Excel table —
-- SQL lets you filter rows, group data, and do calculations
-- on millions of rows instantly.
--
-- THE TABLE STRUCTURE (columns in pizza_sales):
--   pizza_id        — unique row ID
--   order_id        — groups multiple pizzas in one order
--   pizza_name_id   — short code e.g. "hawaiian_m"
--   quantity        — how many of that pizza were ordered
--   order_date      — date of the order
--   order_time      — time of the order
--   unit_price      — price of one pizza
--   total_price     — unit_price × quantity
--   pizza_size      — S / M / L / XL / XXL
--   pizza_category  — Classic / Supreme / Chicken / Veggie
--   pizza_ingredients — list of toppings
--   pizza_name      — full display name
-- =============================================================


-- =============================================================
-- SECTION A: KEY PERFORMANCE INDICATORS (KPIs)
-- =============================================================
-- KPIs are the headline numbers that summarise business health.
-- Stakeholders look at these first before diving into details.


-- A1. TOTAL REVENUE
-- -----------------
-- SUM() adds up every value in a column.
-- We sum total_price across ALL rows to get yearly revenue.
-- AS renames the output column — makes it readable in reports.

SELECT SUM(total_price) AS Total_Revenue
FROM pizza_sales;
-- Expected: $817,860.05


-- A2. AVERAGE ORDER VALUE (AOV)
-- ------------------------------
-- AOV = Total Revenue ÷ Number of Unique Orders
-- COUNT(DISTINCT order_id) counts unique orders, not rows.
-- Why DISTINCT? Because one order can have multiple pizza rows.
-- e.g. Order #5 might appear 3 times (3 different pizzas) —
-- we only want to count it once.

SELECT
    SUM(total_price) / COUNT(DISTINCT order_id) AS Avg_Order_Value
FROM pizza_sales;
-- Expected: ~$38.31 per order


-- A3. TOTAL PIZZAS SOLD
-- ----------------------
-- SUM(quantity) adds up how many individual pizzas were sold.
-- This is different from counting rows, because one row can
-- have quantity = 2 (someone ordered 2 of the same pizza).

SELECT SUM(quantity) AS Total_Pizzas_Sold
FROM pizza_sales;
-- Expected: 49,574


-- A4. TOTAL ORDERS
-- -----------------
-- COUNT(DISTINCT order_id) gives us the number of unique orders.
-- This tells us how many times customers placed an order.

SELECT COUNT(DISTINCT order_id) AS Total_Orders
FROM pizza_sales;
-- Expected: 21,350


-- A5. AVERAGE PIZZAS PER ORDER
-- -----------------------------
-- How many pizzas does a typical customer order at once?
-- CAST(...AS DECIMAL(10,2)) forces the result to show 2 decimal
-- places — without it, integer division would give just "2".
-- Think of CAST like converting a number: 49574 / 21350 = 2.32

SELECT
    CAST(
        CAST(SUM(quantity) AS DECIMAL(10,2)) /
        CAST(COUNT(DISTINCT order_id) AS DECIMAL(10,2))
    AS DECIMAL(10,2)) AS Avg_Pizzas_Per_Order
FROM pizza_sales;
-- Expected: 2.32


-- =============================================================
-- SECTION B: TRENDS OVER TIME
-- =============================================================
-- Trends show patterns — when are we busiest?
-- This helps with staffing, promotions, and planning.


-- B1. DAILY TREND — ORDERS BY DAY OF WEEK
-- -----------------------------------------
-- DATENAME(DW, order_date) extracts the day name from a date.
-- DW = "Day of Week". So 2015-01-01 becomes "Thursday".
-- GROUP BY groups all rows with the same day together.
-- COUNT(DISTINCT order_id) counts orders for each day.
-- Result: tells us which day of the week is busiest.

SELECT
    DATENAME(DW, order_date)        AS Order_Day,
    COUNT(DISTINCT order_id)        AS Total_Orders
FROM pizza_sales
GROUP BY DATENAME(DW, order_date)
ORDER BY Total_Orders DESC;
-- Expected top day: Friday


-- B2. HOURLY TREND — ORDERS BY HOUR
-- -----------------------------------
-- DATEPART(HOUR, order_time) extracts just the hour (0–23).
-- e.g. 13:45:00 → 13 (1pm)
-- ORDER BY ensures results go from midnight to 11pm.
-- Result: tells us the busiest hours of the day.

SELECT
    DATEPART(HOUR, order_time)      AS Order_Hour,
    COUNT(DISTINCT order_id)        AS Total_Orders
FROM pizza_sales
GROUP BY DATEPART(HOUR, order_time)
ORDER BY DATEPART(HOUR, order_time);
-- Expected peaks: 12:00 (noon) and 18:00 (6pm)


-- B3. MONTHLY TREND — REVENUE BY MONTH
-- --------------------------------------
-- DATENAME(MONTH, order_date) extracts the month name.
-- MONTH(order_date) extracts the month as a number (1–12)
-- so we can ORDER BY it correctly (Jan→Dec, not alphabetical).

SELECT
    DATENAME(MONTH, order_date)     AS Order_Month,
    CAST(SUM(total_price) AS DECIMAL(10,2)) AS Monthly_Revenue,
    COUNT(DISTINCT order_id)        AS Monthly_Orders
FROM pizza_sales
GROUP BY DATENAME(MONTH, order_date), MONTH(order_date)
ORDER BY MONTH(order_date);
-- Expected best month: July (~$72,557)


-- =============================================================
-- SECTION C: SALES BREAKDOWN
-- =============================================================
-- Breaking down sales by category and size reveals what
-- customers prefer and where revenue is concentrated.


-- C1. REVENUE & % BY PIZZA CATEGORY
-- ------------------------------------
-- The subquery (SELECT SUM(total_price) FROM pizza_sales)
-- calculates the grand total — we divide each category's
-- revenue by this to get the percentage.
-- A subquery is a query inside a query. The inner one runs
-- first, returns a single number, and the outer query uses it.

SELECT
    pizza_category,
    CAST(SUM(total_price) AS DECIMAL(10,2))         AS Category_Revenue,
    CAST(
        SUM(total_price) * 100.0 /
        (SELECT SUM(total_price) FROM pizza_sales)
    AS DECIMAL(10,2))                                AS Revenue_Pct
FROM pizza_sales
GROUP BY pizza_category
ORDER BY Category_Revenue DESC;
-- Classic leads at ~26.9% of revenue


-- C2. REVENUE & % BY PIZZA SIZE
-- --------------------------------
-- Same pattern as above but grouped by size.
-- ORDER BY pizza_size sorts alphabetically: L, M, S, XL, XXL.

SELECT
    pizza_size,
    CAST(SUM(total_price) AS DECIMAL(10,2))         AS Size_Revenue,
    CAST(
        SUM(total_price) * 100.0 /
        (SELECT SUM(total_price) FROM pizza_sales)
    AS DECIMAL(10,2))                                AS Revenue_Pct,
    SUM(quantity)                                    AS Qty_Sold
FROM pizza_sales
GROUP BY pizza_size
ORDER BY Size_Revenue DESC;
-- Large pizzas dominate in both revenue and quantity


-- C3. PIZZAS SOLD BY CATEGORY (FILTER BY MONTH)
-- -----------------------------------------------
-- WHERE MONTH(order_date) = 2 filters to February only.
-- Change the number to analyse any month (1=Jan, 12=Dec).
-- Remove the WHERE clause entirely to see the full year.

SELECT
    pizza_category,
    SUM(quantity) AS Total_Quantity_Sold
FROM pizza_sales
WHERE MONTH(order_date) = 2          -- Change month number here
GROUP BY pizza_category
ORDER BY Total_Quantity_Sold DESC;


-- =============================================================
-- SECTION D: BEST & WORST SELLERS
-- =============================================================
-- Knowing your top and bottom sellers guides menu decisions:
-- promote winners, reconsider or remove poor performers.


-- D1. TOP 5 PIZZAS BY QUANTITY SOLD
-- ------------------------------------
-- TOP 5 limits results to only the first 5 rows.
-- ORDER BY Total_Pizza_Sold DESC sorts highest → lowest.
-- DESC = descending. ASC = ascending (low to high).

SELECT TOP 5
    pizza_name,
    SUM(quantity) AS Total_Pizza_Sold
FROM pizza_sales
GROUP BY pizza_name
ORDER BY Total_Pizza_Sold DESC;
-- The Classic Deluxe Pizza tops quantity sales


-- D2. BOTTOM 5 PIZZAS BY QUANTITY SOLD
-- ----------------------------------------
-- Same as above but ORDER BY ASC gives us the lowest sellers.
-- These are candidates for menu removal or repositioning.

SELECT TOP 5
    pizza_name,
    SUM(quantity) AS Total_Pizza_Sold
FROM pizza_sales
GROUP BY pizza_name
ORDER BY Total_Pizza_Sold ASC;
-- The Brie Carre Pizza is the lowest seller


-- D3. TOP 5 PIZZAS BY REVENUE
-- ----------------------------
-- Quantity and revenue winners are often different.
-- A premium pizza sold less often can still earn more money.
-- Compare D1 vs D3 to find your "hidden gems".

SELECT TOP 5
    pizza_name,
    CAST(SUM(total_price) AS DECIMAL(10,2)) AS Total_Revenue
FROM pizza_sales
GROUP BY pizza_name
ORDER BY Total_Revenue DESC;
-- The Thai Chicken Pizza leads in revenue


-- D4. BOTTOM 5 PIZZAS BY REVENUE
-- --------------------------------

SELECT TOP 5
    pizza_name,
    CAST(SUM(total_price) AS DECIMAL(10,2)) AS Total_Revenue
FROM pizza_sales
GROUP BY pizza_name
ORDER BY Total_Revenue ASC;


-- =============================================================
-- SECTION E: ADVANCED — FILTERING WITH WHERE
-- =============================================================
-- WHERE clauses let you zoom into a specific time period.
-- This is useful for quarterly reviews or monthly reports.


-- E1. FILTER BY MONTH
-- --------------------
-- MONTH(order_date) = 1  →  January only
-- Replace 1 with any number 1–12.

SELECT
    DATENAME(DW, order_date) AS Order_Day,
    COUNT(DISTINCT order_id) AS Total_Orders
FROM pizza_sales
WHERE MONTH(order_date) = 1
GROUP BY DATENAME(DW, order_date)
ORDER BY Total_Orders DESC;


-- E2. FILTER BY QUARTER
-- ----------------------
-- DATEPART(QUARTER, order_date) = 1  →  Jan, Feb, Mar
-- Q1 = 1, Q2 = 2, Q3 = 3, Q4 = 4

SELECT
    DATENAME(DW, order_date) AS Order_Day,
    COUNT(DISTINCT order_id) AS Total_Orders
FROM pizza_sales
WHERE DATEPART(QUARTER, order_date) = 1
GROUP BY DATENAME(DW, order_date)
ORDER BY Total_Orders DESC;


-- E3. FILTER BY DATE RANGE
-- -------------------------
-- BETWEEN is inclusive on both ends.
-- Use this for custom date ranges like a promotion window.

SELECT
    SUM(total_price)         AS Revenue,
    COUNT(DISTINCT order_id) AS Orders
FROM pizza_sales
WHERE order_date BETWEEN '2015-06-01' AND '2015-08-31';
-- Summer (Jun–Aug) revenue


-- =============================================================
-- SECTION F: BONUS — USEFUL COMBINATIONS
-- =============================================================


-- F1. FULL MONTHLY SUMMARY (Revenue + Orders + Avg Order Value)
-- --------------------------------------------------------------
-- Multiple metrics in one query — great for executive reports.

SELECT
    DATENAME(MONTH, order_date)                         AS Month,
    MONTH(order_date)                                   AS Month_Num,
    COUNT(DISTINCT order_id)                            AS Total_Orders,
    SUM(quantity)                                       AS Pizzas_Sold,
    CAST(SUM(total_price) AS DECIMAL(10,2))             AS Revenue,
    CAST(SUM(total_price) / COUNT(DISTINCT order_id) AS DECIMAL(10,2)) AS Avg_Order_Value
FROM pizza_sales
GROUP BY DATENAME(MONTH, order_date), MONTH(order_date)
ORDER BY MONTH(order_date);


-- F2. CATEGORY PERFORMANCE BY MONTH
-- ------------------------------------
-- See which category dominates each month.
-- Useful for spotting seasonal preferences.

SELECT
    DATENAME(MONTH, order_date)                         AS Month,
    pizza_category,
    CAST(SUM(total_price) AS DECIMAL(10,2))             AS Revenue
FROM pizza_sales
GROUP BY DATENAME(MONTH, order_date), MONTH(order_date), pizza_category
ORDER BY MONTH(order_date), Revenue DESC;


-- =============================================================
-- END OF FILE
-- =============================================================
-- KEY SQL CONCEPTS USED IN THIS FILE:
--
--  SELECT        — choose which columns to show
--  FROM          — which table to read from
--  WHERE         — filter rows (like Excel filter)
--  GROUP BY      — combine rows by a category
--  ORDER BY      — sort results (ASC = low→high, DESC = high→low)
--  SUM()         — add up numbers
--  COUNT()       — count rows
--  COUNT(DISTINCT) — count unique values only
--  CAST()        — convert data type (e.g. add decimal places)
--  DATENAME()    — extract readable part of a date (e.g. "Monday")
--  DATEPART()    — extract numeric part of a date (e.g. 7 for July)
--  TOP N         — limit results to N rows
--  Subquery      — a query nested inside another query
-- =============================================================
