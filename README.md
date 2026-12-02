# E-Commerce Database System — CSE303 Mini Project

**Independent University, Bangladesh (IUB) · CSE303 Database Management Lab · Summer 2026**
**Section 01, Group 08:** Maliha Ahmed (2330871), Nabil Ahmed (2210345), Fahim Shahriyar Shawon (2330569)

This repository contains all the code for the project:

| Task | What | Where |
|---|---|---|
| 2 | Tables, constraints, sample data, triggers | [`database/01_schema_and_data.sql`](database/01_schema_and_data.sql) |
| 2 | User access control (GRANT / REVOKE) | [`database/02_user_access.sql`](database/02_user_access.sql) |
| 2 | SQL queries (a)–(j) | [`database/03_queries.sql`](database/03_queries.sql) |
| 2 | Statements that show each trigger working | [`database/04_trigger_tests.sql`](database/04_trigger_tests.sql) |
| 6 | Web application: registration, login, product CRUD | [`app/`](app) |
| 6 | Screenshots of every page and operation | [`screenshots/`](screenshots) |

## Task 6: E-Commerce Management Web Application

Built with **PHP 8 (PDO)** and **MySQL / MariaDB**, no framework.

- **User registration** – username, email and password; validated on the server; duplicate usernames and emails are rejected. Passwords are stored only as bcrypt hashes (`password_hash`) in the `APP_USER` table.
- **User login** – sign in with username or email; the session ID is regenerated on login; wrong credentials show an error.
- **Product management page** (login required) – works on the `PRODUCT` table of `ecommerce_db`:
  - **Create**: add a product (ID, name, brand, price, stock, status, category, supplier, description).
  - **Read**: list all products with their category and supplier names, search by name/brand, filter by category.
  - **Update**: edit any product's details.
  - **Delete**: remove a product after confirming. Products that appear in existing orders are protected by the `ORDER_DETAIL` foreign key, and the page explains why they can't be deleted.
- **Security**: prepared statements against SQL injection, output escaping against XSS, CSRF tokens on every form that changes data, and logout over POST.

### Files

```
app/
  index.php            redirects to login or products
  register.php         user registration
  login.php            user login
  logout.php           ends the session
  products.php         product list (Read), search and filter
  product_form.php     add (Create) and edit (Update) form
  product_delete.php   Delete
  style.css
  includes/            config, DB connection, session/auth helpers, page header/footer
database/              SQL scripts (see table above)
tools/take_screenshots.py   regenerates the screenshots automatically
tools/er_diagram/           ER diagram (Chen notation, with attribute domains) as SVG/PNG
```

## How to run

Requirements: [XAMPP](https://www.apachefriends.org/) (PHP 8 + MariaDB) or any PHP 8 with MySQL 8.

1. Start **Apache** and **MySQL** from the XAMPP Control Panel.
2. Create the database (this also creates the `APP_USER` table): in phpMyAdmin
   (<http://localhost/phpmyadmin>) import `database/01_schema_and_data.sql`, then `02_user_access.sql`.
   Or from a terminal:
   ```
   C:\xampp\mysql\bin\mysql.exe -u root < database\01_schema_and_data.sql
   C:\xampp\mysql\bin\mysql.exe -u root < database\02_user_access.sql
   ```
3. Put the app in XAMPP's web folder, either by copying `app` to `C:\xampp\htdocs\ecommerce`, or
   (keeping one copy of the code) by linking it, in PowerShell:
   ```
   New-Item -ItemType Junction -Path C:\xampp\htdocs\ecommerce -Target <path-to-repo>\app
   ```
4. Open <http://localhost/ecommerce>. If Apache uses another port (check `Listen` in
   `C:\xampp\apache\conf\httpd.conf`), add it, e.g. <http://localhost:3000/ecommerce>.
5. Click **Register** to create an account, then log in.

Without Apache, PHP's built-in server also works: `C:\xampp\php\php.exe -S localhost:8000 -t app`,
then open <http://localhost:8000>.

The connection uses `root` with no password by default (XAMPP's default). To use other settings, set the environment variables `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` and `DB_PASS`, or edit [`app/includes/config.php`](app/includes/config.php).

### Demo account used for the screenshots

The screenshot script registers this account on a freshly created database:
username `group08`, password `Demo@2026pass`. It is only for local testing.

### Regenerating the screenshots

```
pip install playwright
C:\xampp\mysql\bin\mysql.exe -u root < database\01_schema_and_data.sql
python tools\take_screenshots.py
```
(The app must be running on <http://localhost:8000>. The script uses the Microsoft Edge already installed on Windows.)
