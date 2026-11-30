-- =====================================================================
-- Task 2: User access control (GRANT / REVOKE)
-- Run after 01_schema_and_data.sql:  mysql -u root < database/02_user_access.sql
-- =====================================================================

DROP USER IF EXISTS 'ecom_admin'@'localhost';
DROP USER IF EXISTS 'sales_staff'@'localhost';
DROP USER IF EXISTS 'report_viewer'@'localhost';

-- Full control of the e-commerce database
CREATE USER 'ecom_admin'@'localhost' IDENTIFIED BY 'Admin@123';
GRANT ALL PRIVILEGES ON ecommerce_db.* TO 'ecom_admin'@'localhost';

-- Sales staff: read products, manage orders and order lines
CREATE USER 'sales_staff'@'localhost' IDENTIFIED BY 'Sales@123';
GRANT SELECT ON ecommerce_db.PRODUCT TO 'sales_staff'@'localhost';
GRANT SELECT, INSERT, UPDATE ON ecommerce_db.ORDERS TO 'sales_staff'@'localhost';
GRANT SELECT, INSERT, UPDATE ON ecommerce_db.ORDER_DETAIL TO 'sales_staff'@'localhost';

-- Read-only reporting account
CREATE USER 'report_viewer'@'localhost' IDENTIFIED BY 'Report@123';
GRANT SELECT ON ecommerce_db.* TO 'report_viewer'@'localhost';

-- Remove a privilege
REVOKE UPDATE ON ecommerce_db.ORDER_DETAIL FROM 'sales_staff'@'localhost';

SHOW GRANTS FOR 'sales_staff'@'localhost';
