-- =====================================================================
-- Task 2: statements that show each trigger working.
-- NOTE: these change the sample data. Re-run 01_schema_and_data.sql to reset.
-- The second INSERT is expected to fail with ERROR 1644 (45000).
--   mysql -u root --force < database/04_trigger_tests.sql
-- =====================================================================
USE ecommerce_db;

-- (a) Stock check before inserting an order line
INSERT INTO ORDERS VALUES (5006,'2026-11-10 11:00:00','Pending',
       'House 7, Road 2, Uttara, Dhaka',0.00,1002);

-- Works: 2 mice requested, 100 in stock
INSERT INTO ORDER_DETAIL (Order_ID, Line_No, Product_ID, Quantity, Unit_Price)
VALUES (5006, 1, 5, 2, 1200.00);

-- Rejected: 10 air fryers requested, only 5 in stock
INSERT INTO ORDER_DETAIL (Order_ID, Line_No, Product_ID, Quantity, Unit_Price)
VALUES (5006, 2, 8, 10, 9500.00);

SELECT * FROM ORDER_DETAIL WHERE Order_ID = 5006;

-- (b) Final amount recalculated on update: 77400 + 4000 - 1500 = 79900
UPDATE PAYMENT
SET Tax = 4000.00, Discount = 1500.00
WHERE Payment_ID = 9001;

SELECT Payment_ID, Amount, Tax, Discount FROM PAYMENT WHERE Payment_ID = 9001;

-- (c) Deleted order copied into ORDER_LOG
DELETE FROM ORDERS WHERE Order_ID = 5005;

SELECT * FROM ORDER_LOG;
