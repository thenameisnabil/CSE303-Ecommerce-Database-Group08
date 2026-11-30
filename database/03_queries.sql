-- =====================================================================
-- Task 2: SQL queries (a) - (j)
-- =====================================================================
USE ecommerce_db;

-- a. Customer name, email and membership level for all customers
SELECT CONCAT(First_Name, ' ', Last_Name) AS Customer_Name,
       Email,
       Membership_Level
FROM CUSTOMER;

-- b. Product name, brand and price for all products
SELECT Product_Name, Brand, Price
FROM PRODUCT;

-- c. Customers whose names contain "man" and their email addresses
SELECT CONCAT(First_Name, ' ', Last_Name) AS Customer_Name,
       Email
FROM CUSTOMER
WHERE CONCAT(First_Name, ' ', Last_Name) LIKE '%man%';

-- d. Order ID, customer name, order date and total amount for all orders
SELECT O.Order_ID,
       CONCAT(C.First_Name, ' ', C.Last_Name) AS Customer_Name,
       O.Order_Date,
       O.Total_Amount
FROM ORDERS O
JOIN CUSTOMER C ON O.Customer_ID = C.Customer_ID;

-- e. Products whose price is greater than the average price of all products
SELECT Product_Name, Price
FROM PRODUCT
WHERE Price > (SELECT AVG(Price) FROM PRODUCT);

-- f. Total number of products available in each category
SELECT C.Category_Name,
       COUNT(P.Product_ID) AS Total_Products,
       COUNT(CASE WHEN P.Availability_Status = 'Available'
                  THEN 1 END) AS Available_Products
FROM CATEGORY C
LEFT JOIN PRODUCT P ON C.Category_ID = P.Category_ID
GROUP BY C.Category_ID, C.Category_Name
ORDER BY C.Category_Name;

-- g. Categories where the average product price is greater than 5,000
SELECT C.Category_Name,
       AVG(P.Price) AS Average_Price
FROM CATEGORY C
JOIN PRODUCT P ON C.Category_ID = P.Category_ID
GROUP BY C.Category_ID, C.Category_Name
HAVING AVG(P.Price) > 5000
ORDER BY C.Category_Name;

-- h. Warehouse name, location and storage capacity for all warehouses
SELECT Warehouse_Name, Location, Storage_Capacity
FROM WAREHOUSE;

-- i. Customer name and order date for all pending orders
SELECT CONCAT(C.First_Name, ' ', C.Last_Name) AS Customer_Name,
       O.Order_Date
FROM ORDERS O
JOIN CUSTOMER C ON O.Customer_ID = C.Customer_ID
WHERE O.Order_Status = 'Pending';

-- j. Total purchase amount made by each customer (cancelled orders excluded)
SELECT C.Customer_ID,
       CONCAT(C.First_Name, ' ', C.Last_Name) AS Customer_Name,
       COALESCE(SUM(O.Total_Amount), 0) AS Total_Purchase_Amount
FROM CUSTOMER C
LEFT JOIN ORDERS O ON C.Customer_ID = O.Customer_ID
                  AND O.Order_Status <> 'Cancelled'
GROUP BY C.Customer_ID, C.First_Name, C.Last_Name;
