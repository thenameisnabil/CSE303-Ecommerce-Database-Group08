"""
Walks through every page/operation of the web app and saves screenshots
for the Task 6 section of the report.

Requirements: pip install playwright   (uses the Microsoft Edge already on Windows)
Before running: reset the database (mysql -u root < database/01_schema_and_data.sql)
and start the app (php -S localhost:8000 -t app).

    python tools/take_screenshots.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8000"
OUT = Path(__file__).resolve().parent.parent / "screenshots"
OUT.mkdir(exist_ok=True)

USER, EMAIL, PASSWORD = "group08", "group08@example.com", "Demo@2026pass"


def shot(page, name):
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
    print("saved", name)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1.5)

    # 1. Registration
    page.goto(f"{BASE}/register.php")
    shot(page, "01_register_page")
    page.fill("[name=username]", "ab")
    page.fill("[name=email]", "not-an-email")
    page.fill("[name=password]", "short")
    page.fill("[name=confirm_password]", "different")
    page.click("main button[type=submit]")
    shot(page, "02_register_validation_errors")
    page.goto(f"{BASE}/register.php")
    page.fill("[name=username]", USER)
    page.fill("[name=email]", EMAIL)
    page.fill("[name=password]", PASSWORD)
    page.fill("[name=confirm_password]", PASSWORD)
    shot(page, "03_register_filled")
    page.click("main button[type=submit]")
    shot(page, "04_register_success")

    # 2. Login
    page.fill("[name=login]", USER)
    page.fill("[name=password]", "wrong-password")
    page.click("main button[type=submit]")
    shot(page, "05_login_failed")
    page.goto(f"{BASE}/login.php")
    page.fill("[name=login]", USER)
    page.fill("[name=password]", PASSWORD)
    shot(page, "06_login_filled")
    page.click("main button[type=submit]")

    # 3. Read: product management page
    shot(page, "07_products_list")

    # 4. Create
    page.click("text=+ Add Product")
    page.fill("[name=Product_Name]", "Asus VivoBook 14")
    page.fill("[name=Brand]", "Asus")
    page.fill("[name=Price]", "58000")
    page.fill("[name=Stock_Quantity]", "12")
    page.select_option("[name=Category_ID]", label="Laptops")
    page.select_option("[name=Supplier_ID]", label="TechSource Ltd.")
    page.fill("[name=Description]", "14 inch laptop, 8GB RAM, 512GB SSD")
    shot(page, "08_add_product_form")
    page.click("main button[type=submit]")
    shot(page, "09_product_added")

    # 5. Update
    page.click("tr:has-text('Asus VivoBook 14') >> text=Edit")
    page.fill("[name=Product_Name]", "Asus VivoBook 14 OLED")
    page.fill("[name=Price]", "61500")
    page.fill("[name=Stock_Quantity]", "9")
    page.fill("[name=Description]", "14 inch OLED laptop, 16GB RAM, 512GB SSD")
    shot(page, "10_edit_product_form")
    page.click("main button[type=submit]")
    shot(page, "11_product_updated")

    # 6. Search / filter (part of Read)
    page.fill("[name=q]", "Asus")
    page.click("text=Filter")
    shot(page, "12_search_products")
    page.goto(f"{BASE}/products.php")

    # 7. Delete (confirmation dialog is accepted automatically)
    page.on("dialog", lambda d: d.accept())
    page.click("tr:has-text('Asus VivoBook 14 OLED') >> text=Delete")
    page.wait_for_load_state()
    shot(page, "13_product_deleted")

    # Delete blocked by the foreign key from ORDER_DETAIL
    page.click("tr:has-text('Dell Inspiron 15') >> text=Delete")
    page.wait_for_load_state()
    shot(page, "14_delete_blocked_by_orders")

    # 8. Logout, then protected page redirects to login
    page.click("text=Log out")
    shot(page, "15_logged_out")
    page.goto(f"{BASE}/products.php")
    shot(page, "16_protected_page_requires_login")

    browser.close()
