-- =====================================================================
-- CSE303 Mini Project - E-Commerce Database System (Section 01, Group 08)
-- Task 2: tables, constraints, sample data, triggers
-- Task 6: APP_USER table for the web application's login system
--
-- Run:  mysql -u root < database/01_schema_and_data.sql
-- (Re-runnable: the database is dropped and created again.)
-- =====================================================================

DROP DATABASE IF EXISTS ecommerce_db;
CREATE DATABASE ecommerce_db;
USE ecommerce_db;

-- ---------------------------------------------------------------------
-- Tables (parent-to-child order so every FOREIGN KEY target exists)
-- ---------------------------------------------------------------------

CREATE TABLE CATEGORY (
    Category_ID    INT PRIMARY KEY,
    Category_Name  VARCHAR(50) NOT NULL UNIQUE,
    Description    TEXT,
    CONSTRAINT chk_category_id CHECK (Category_ID > 0)
);

CREATE TABLE SUPPLIER (
    Supplier_ID     INT PRIMARY KEY,
    Company_Name    VARCHAR(100) NOT NULL UNIQUE,
    Contact_Person  VARCHAR(100),
    Phone_Number    VARCHAR(15),
    Email           VARCHAR(100) UNIQUE,
    Address         VARCHAR(255),
    CONSTRAINT chk_supplier_id    CHECK (Supplier_ID > 0),
    CONSTRAINT chk_supplier_phone CHECK (Phone_Number REGEXP '^[+0-9]+$'),
    CONSTRAINT chk_supplier_email CHECK (Email LIKE '%_@_%._%')
);

CREATE TABLE WAREHOUSE (
    Warehouse_ID      INT PRIMARY KEY,
    Warehouse_Name    VARCHAR(100) NOT NULL UNIQUE,
    Location          VARCHAR(150) NOT NULL,
    Storage_Capacity  INT NOT NULL,
    CONSTRAINT chk_warehouse_id       CHECK (Warehouse_ID > 0),
    CONSTRAINT chk_warehouse_capacity CHECK (Storage_Capacity > 0)
);

CREATE TABLE PRODUCT (
    Product_ID          INT PRIMARY KEY,
    Product_Name        VARCHAR(100) NOT NULL,
    Brand               VARCHAR(50),
    Price               DECIMAL(10,2) NOT NULL,
    Stock_Quantity      INT NOT NULL DEFAULT 0,
    Description         TEXT,
    Availability_Status ENUM('Available','Out of Stock','Discontinued')
                        NOT NULL DEFAULT 'Available',
    Category_ID         INT NOT NULL,
    Supplier_ID         INT NOT NULL,
    CONSTRAINT chk_product_id    CHECK (Product_ID > 0),
    CONSTRAINT chk_product_price CHECK (Price > 0),
    CONSTRAINT chk_product_stock CHECK (Stock_Quantity >= 0),
    CONSTRAINT fk_product_category FOREIGN KEY (Category_ID)
        REFERENCES CATEGORY(Category_ID),
    CONSTRAINT fk_product_supplier FOREIGN KEY (Supplier_ID)
        REFERENCES SUPPLIER(Supplier_ID)
);

CREATE TABLE PRODUCT_WAREHOUSE (
    Product_ID      INT,
    Warehouse_ID    INT,
    Quantity_Stored INT NOT NULL DEFAULT 0,
    PRIMARY KEY (Product_ID, Warehouse_ID),
    CONSTRAINT chk_pw_quantity CHECK (Quantity_Stored >= 0),
    CONSTRAINT fk_pw_product FOREIGN KEY (Product_ID)
        REFERENCES PRODUCT(Product_ID) ON DELETE CASCADE,
    CONSTRAINT fk_pw_warehouse FOREIGN KEY (Warehouse_ID)
        REFERENCES WAREHOUSE(Warehouse_ID) ON DELETE CASCADE
);

CREATE TABLE CUSTOMER (
    Customer_ID        INT PRIMARY KEY,
    First_Name         VARCHAR(50) NOT NULL,
    Last_Name          VARCHAR(50) NOT NULL,
    Email              VARCHAR(100) NOT NULL UNIQUE,
    Street             VARCHAR(100),
    City               VARCHAR(50),
    Postal_Code        VARCHAR(10),
    Registration_Date  DATE NOT NULL,
    Membership_Level   ENUM('Bronze','Silver','Gold','Platinum')
                       NOT NULL DEFAULT 'Bronze',
    CONSTRAINT chk_customer_id    CHECK (Customer_ID > 0),
    CONSTRAINT chk_customer_email CHECK (Email LIKE '%_@_%._%')
);

CREATE TABLE CUSTOMER_PHONE (
    Customer_ID   INT,
    Phone_Number  VARCHAR(15),
    PRIMARY KEY (Customer_ID, Phone_Number),
    CONSTRAINT chk_cphone CHECK (Phone_Number REGEXP '^[+0-9]+$'),
    CONSTRAINT fk_cphone_customer FOREIGN KEY (Customer_ID)
        REFERENCES CUSTOMER(Customer_ID) ON DELETE CASCADE
);

CREATE TABLE ORDERS (
    Order_ID          INT PRIMARY KEY,
    Order_Date        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Order_Status      ENUM('Pending','Processing','Shipped','Delivered','Cancelled')
                      NOT NULL DEFAULT 'Pending',
    Shipping_Address  VARCHAR(255) NOT NULL,
    Total_Amount      DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    Customer_ID       INT NOT NULL,
    CONSTRAINT chk_order_id    CHECK (Order_ID > 0),
    CONSTRAINT chk_order_total CHECK (Total_Amount >= 0),
    CONSTRAINT fk_order_customer FOREIGN KEY (Customer_ID)
        REFERENCES CUSTOMER(Customer_ID)
);

CREATE TABLE ORDER_DETAIL (
    Order_ID    INT,
    Line_No     INT,
    Product_ID  INT NOT NULL,
    Quantity    INT NOT NULL,
    Unit_Price  DECIMAL(10,2) NOT NULL,
    Subtotal    DECIMAL(12,2) GENERATED ALWAYS AS (Quantity * Unit_Price) STORED,
    PRIMARY KEY (Order_ID, Line_No),
    UNIQUE (Order_ID, Product_ID),
    CONSTRAINT chk_od_line     CHECK (Line_No > 0),
    CONSTRAINT chk_od_quantity CHECK (Quantity > 0),
    CONSTRAINT chk_od_price    CHECK (Unit_Price > 0),
    CONSTRAINT fk_od_order FOREIGN KEY (Order_ID)
        REFERENCES ORDERS(Order_ID) ON DELETE CASCADE,
    CONSTRAINT fk_od_product FOREIGN KEY (Product_ID)
        REFERENCES PRODUCT(Product_ID)
);

CREATE TABLE PAYMENT (
    Payment_ID      INT PRIMARY KEY,
    Payment_Date    DATETIME NOT NULL,
    Amount          DECIMAL(12,2) NOT NULL,
    Tax             DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    Discount        DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    Payment_Method  ENUM('Credit Card','Debit Card','Mobile Banking',
                         'Bank Transfer','Cash on Delivery') NOT NULL,
    Payment_Status  ENUM('Pending','Completed','Failed','Refunded')
                    NOT NULL DEFAULT 'Pending',
    Order_ID        INT NOT NULL,
    CONSTRAINT chk_payment_id       CHECK (Payment_ID > 0),
    CONSTRAINT chk_payment_amount   CHECK (Amount > 0),
    CONSTRAINT chk_payment_tax      CHECK (Tax >= 0),
    CONSTRAINT chk_payment_discount CHECK (Discount >= 0),
    CONSTRAINT fk_payment_order FOREIGN KEY (Order_ID)
        REFERENCES ORDERS(Order_ID)
);

-- Log table used by trigger (c)
CREATE TABLE ORDER_LOG (
    Log_ID            INT AUTO_INCREMENT PRIMARY KEY,
    Order_ID          INT,
    Order_Date        DATETIME,
    Order_Status      VARCHAR(20),
    Shipping_Address  VARCHAR(255),
    Total_Amount      DECIMAL(12,2),
    Customer_ID       INT,
    Deleted_At        DATETIME NOT NULL
);

-- Task 6: accounts for the web application (passwords stored as bcrypt hashes)
CREATE TABLE APP_USER (
    User_ID        INT AUTO_INCREMENT PRIMARY KEY,
    Username       VARCHAR(30)  NOT NULL UNIQUE,
    Email          VARCHAR(100) NOT NULL UNIQUE,
    Password_Hash  VARCHAR(255) NOT NULL,
    Created_At     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_app_user_email CHECK (Email LIKE '%_@_%._%')
);

-- ---------------------------------------------------------------------
-- Sample data
-- ---------------------------------------------------------------------

INSERT INTO CATEGORY VALUES
(1,'Laptops','Notebook and ultrabook computers'),
(2,'Mobile Phones','Smartphones and feature phones'),
(3,'Accessories','Mouse, keyboard and other peripherals'),
(4,'Home Appliances','Kitchen and household appliances');

INSERT INTO SUPPLIER VALUES
(1,'TechSource Ltd.','Rahim Uddin','+8801711000001','info@techsource.com','Bashundhara, Dhaka'),
(2,'Mobile World Supplies','Karim Hasan','+8801811000002','sales@mobileworld.com','Agrabad, Chattogram'),
(3,'Global Gadgets BD','Farhana Islam','+8801911000003','contact@globalgadgets.com','Zindabazar, Sylhet');

INSERT INTO WAREHOUSE VALUES
(1,'Dhaka Central Warehouse','Tejgaon, Dhaka',50000),
(2,'Chattogram Port Warehouse','Agrabad, Chattogram',30000),
(3,'Sylhet Regional Warehouse','Zindabazar, Sylhet',15000);

INSERT INTO PRODUCT VALUES
(1,'Dell Inspiron 15','Dell',75000.00,15,'15.6 inch laptop, 16GB RAM','Available',1,1),
(2,'HP Pavilion 14','HP',68000.00,10,'14 inch laptop, 512GB SSD','Available',1,1),
(3,'Samsung Galaxy A54','Samsung',42000.00,25,'6.4 inch AMOLED smartphone','Available',2,2),
(4,'Xiaomi Redmi Note 12','Xiaomi',24000.00,40,'6.67 inch smartphone','Available',2,2),
(5,'Logitech Wireless Mouse','Logitech',1200.00,100,'2.4GHz wireless mouse','Available',3,3),
(6,'A4Tech Keyboard','A4Tech',1500.00,8,'Wired USB keyboard','Available',3,3),
(7,'Walton Rice Cooker','Walton',4500.00,30,'1.8 litre rice cooker','Available',4,3),
(8,'Philips Air Fryer','Philips',9500.00,5,'4.1 litre air fryer','Available',4,3);

INSERT INTO PRODUCT_WAREHOUSE VALUES
(1,1,10),(1,2,5),(2,1,10),(3,1,15),(3,2,10),(4,1,20),(4,2,20),
(5,1,60),(5,3,40),(6,3,8),(7,2,30),(8,1,5);

INSERT INTO CUSTOMER VALUES
(1001,'Abdur','Rahman','abdur.rahman@gmail.com','House 12, Road 5, Dhanmondi','Dhaka','1209','2025-03-10','Gold'),
(1002,'Nusrat','Jahan','nusrat.jahan@gmail.com','House 7, Road 2, Uttara','Dhaka','1230','2025-05-21','Silver'),
(1003,'Salman','Hossain','salman.hossain@gmail.com','45 Agrabad C/A','Chattogram','4100','2024-11-02','Platinum'),
(1004,'Tania','Akter','tania.akter@gmail.com','Block B, Zindabazar','Sylhet','3100','2026-01-15','Bronze'),
(1005,'Imran','Chowdhury','imran.chowdhury@gmail.com','House 3, Road 9, Banani','Dhaka','1213','2026-02-28','Bronze');

INSERT INTO CUSTOMER_PHONE VALUES
(1001,'01711111111'),(1001,'01911111111'),(1002,'01811111112'),
(1003,'01611111113'),(1004,'01511111114'),(1005,'01311111115');

INSERT INTO ORDERS VALUES
(5001,'2026-10-05 10:30:00','Delivered','House 12, Road 5, Dhanmondi, Dhaka',77400.00,1001),
(5002,'2026-10-18 14:15:00','Pending','House 7, Road 2, Uttara, Dhaka',42000.00,1002),
(5003,'2026-10-25 09:45:00','Shipped','45 Agrabad C/A, Chattogram',49500.00,1003),
(5004,'2026-11-02 16:20:00','Pending','House 12, Road 5, Dhanmondi, Dhaka',13500.00,1001),
(5005,'2026-11-05 11:05:00','Cancelled','Block B, Zindabazar, Sylhet',9500.00,1004);

INSERT INTO ORDER_DETAIL (Order_ID, Line_No, Product_ID, Quantity, Unit_Price) VALUES
(5001,1,1,1,75000.00),(5001,2,5,2,1200.00),
(5002,1,3,1,42000.00),
(5003,1,4,2,24000.00),(5003,2,6,1,1500.00),
(5004,1,7,3,4500.00),
(5005,1,8,1,9500.00);

INSERT INTO PAYMENT VALUES
(9001,'2026-10-05 10:45:00',80270.00,3870.00,1000.00,'Credit Card','Completed',5001),
(9002,'2026-10-18 14:30:00',43600.00,2100.00,500.00,'Mobile Banking','Pending',5002),
(9003,'2026-10-25 10:00:00',51975.00,2475.00,0.00,'Debit Card','Pending',5003);

-- ---------------------------------------------------------------------
-- Triggers
-- ---------------------------------------------------------------------
DELIMITER $$

-- (a) Check stock before inserting an order line
CREATE TRIGGER trg_check_stock_before_order_detail
BEFORE INSERT ON ORDER_DETAIL
FOR EACH ROW
BEGIN
    DECLARE v_stock INT;

    SELECT Stock_Quantity INTO v_stock
    FROM PRODUCT
    WHERE Product_ID = NEW.Product_ID;

    IF NEW.Quantity > v_stock THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Order prevented: requested quantity exceeds available stock';
    END IF;
END$$

-- (b) Final_Amount = Total_Amount + Tax - Discount, stored in PAYMENT.Amount
CREATE TRIGGER trg_calculate_final_amount
BEFORE UPDATE ON PAYMENT
FOR EACH ROW
BEGIN
    DECLARE v_total DECIMAL(12,2);

    SELECT Total_Amount INTO v_total
    FROM ORDERS
    WHERE Order_ID = NEW.Order_ID;

    SET NEW.Amount = v_total + NEW.Tax - NEW.Discount;
END$$

-- (c) Keep a copy of every deleted order in ORDER_LOG
CREATE TRIGGER trg_log_deleted_order
BEFORE DELETE ON ORDERS
FOR EACH ROW
BEGIN
    INSERT INTO ORDER_LOG
    (
        Order_ID, Order_Date, Order_Status, Shipping_Address,
        Total_Amount, Customer_ID, Deleted_At
    )
    VALUES
    (
        OLD.Order_ID, OLD.Order_Date, OLD.Order_Status, OLD.Shipping_Address,
        OLD.Total_Amount, OLD.Customer_ID, NOW()
    );
END$$

DELIMITER ;
