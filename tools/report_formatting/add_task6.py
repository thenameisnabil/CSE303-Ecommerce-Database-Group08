"""
Builds the final report: takes the formatted Task 1-5 report, adds ORDER BY to
queries (f) and (g), and appends the Task 6 section (description, GitHub link,
APP_USER table, screenshots). Everything is Times New Roman 12pt black.

    python tools/report_formatting/add_task6.py
"""
import copy
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "report" / "Section01_Group08_Task1_to_Task5_formatted.docx"
OUT = ROOT / "report" / "Section01_Group08_Final_Report.docx"
SHOTS = ROOT / "screenshots"
REPO_URL = "https://github.com/thenameisnabil/CSE303-Ecommerce-Database-Group08"

FONT = "Times New Roman"
BLACK = RGBColor(0, 0, 0)

doc = docx.Document(str(SRC))
body = doc.element.body


# ---------------------------------------------------------------- new ER diagram + legend
def replace_image(old_partname, png_path, width_in):
    """Swap the picture stored at old_partname and resize its frame to the new aspect ratio."""
    from PIL import Image
    w_px, h_px = Image.open(png_path).size
    cx = int(width_in * 914400)
    cy = int(cx * h_px / w_px)
    for blip in body.iter(qn("a:blip")):
        part = doc.part.related_parts[blip.get(qn("r:embed"))]
        if str(part.partname) != old_partname:
            continue
        part._blob = Path(png_path).read_bytes()
        for anc in blip.iterancestors():
            if anc.tag == qn("wp:inline"):
                anc.find(qn("wp:extent")).set("cx", str(cx)); anc.find(qn("wp:extent")).set("cy", str(cy))
                break
        for ext in blip.getparent().getparent().iter(qn("a:ext")):
            ext.set("cx", str(cx)); ext.set("cy", str(cy))
        return True
    return False


ER = ROOT / "tools" / "er_diagram"
assert replace_image("/word/media/image6.png", ER / "er_diagram.png", 6.2), "ER diagram image not found"
assert replace_image("/word/media/image4.png", ER / "er_legend.png", 6.2), "legend image not found"


def text_of(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


# ---------------------------------------------------------------- ORDER BY fix
def add_order_by_after(old_text, new_text):
    for p in body.iter(qn("w:p")):
        if text_of(p) == old_text:
            for t in p.iter(qn("w:t")):
                if t.text == old_text:
                    t.text = new_text
            new_p = copy.deepcopy(p)
            for t in new_p.iter(qn("w:t")):
                if t.text == new_text:
                    t.text = "ORDER BY C.Category_Name;"
            p.addnext(new_p)
            return True
    return False


assert add_order_by_after("GROUP BY C.Category_ID, C.Category_Name;", "GROUP BY C.Category_ID, C.Category_Name"), "query f not found"
assert add_order_by_after("HAVING AVG(P.Price) > 5000;", "HAVING AVG(P.Price) > 5000"), "query g not found"

# ------------------------------------------------ remove trailing empty paragraphs
kids = list(body)
for el in reversed(kids[:-1]):  # last child is sectPr
    if el.tag == qn("w:p") and not text_of(el).strip() and not list(el.iter(qn("w:drawing"))):
        body.remove(el)
    else:
        break


# ---------------------------------------------------------------- helpers
def style_run(run, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(12)
    run.font.color.rgb = BLACK
    run.font.bold = bold
    run.font.italic = italic
    rfonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    return run


def para(text="", bold=False, italic=False, align=None, space_after=6, keep_next=False, indent=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(0)
    pf.line_spacing = 1.15
    if align:
        p.alignment = align
    if keep_next:
        pf.keep_with_next = True
    if indent:
        pf.left_indent = Inches(indent)
    if text:
        style_run(p.add_run(text), bold=bold, italic=italic)
    return p


def rich(parts, **kw):
    """parts: list of (text, bold) pairs in one paragraph."""
    p = para(**kw)
    for text, bold in parts:
        style_run(p.add_run(text), bold=bold)
    return p


def heading(text, space_before=12):
    p = para(text, bold=True, keep_next=True)
    p.paragraph_format.space_before = Pt(space_before)
    return p


def shade(p, fill="F2F2F2"):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def code_block(lines):
    for i, line in enumerate(lines):
        p = para(line, space_after=0 if i < len(lines) - 1 else 8)
        p.paragraph_format.line_spacing = 1.0
        shade(p)


def hyperlink(p, url, text):
    r_id = doc.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)
    color = OxmlElement("w:color"); color.set(qn("w:val"), "000000")
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single")
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "24")
    szcs = OxmlElement("w:szCs"); szcs.set(qn("w:val"), "24")
    for child in (fonts, color, sz, szcs, u):
        rPr.append(child)
    t = OxmlElement("w:t"); t.text = text
    r.append(rPr); r.append(t); link.append(r)
    p._p.append(link)


# ---------------------------------------------------------------- Task 6 content
title = para("Task 6: User Authentication and Database Connectivity", bold=True, keep_next=True)
title.paragraph_format.space_before = Pt(18)

para("We developed an E-Commerce Management Web Application that connects to the ecommerce_db "
     "database created in Task 2. New users can register, registered users can log in, and after "
     "logging in users can create, view, update and delete product records. All user accounts and "
     "product records are stored permanently in the MySQL database.")

heading("GitHub repository")
p = para()
style_run(p.add_run("All the code (SQL scripts, web application and screenshots) is available at: "))
hyperlink(p, REPO_URL, REPO_URL)

heading("Technology used")
for label, value in [
    ("Back end: ", "PHP 8 with PDO (PHP Data Objects) for database access"),
    ("Database: ", "MySQL (ecommerce_db), run with XAMPP"),
    ("Front end: ", "HTML and CSS (no framework)"),
    ("Web server: ", "Apache in XAMPP (the PHP built-in server also works)"),
    ("Database tool: ", "phpMyAdmin in XAMPP, to import the SQL script and view the tables"),
]:
    rich([(label, True), (value, False)], indent=0.25, space_after=2)

heading("Database connectivity")
para("The application connects to ecommerce_db through PDO with prepared statements. Product "
     "management works directly on the PRODUCT table (with CATEGORY and SUPPLIER for the drop-down "
     "lists). To store user accounts permanently, one new table, APP_USER, was added to the database:")
code_block([
    "CREATE TABLE APP_USER (",
    "    User_ID        INT AUTO_INCREMENT PRIMARY KEY,",
    "    Username       VARCHAR(30)  NOT NULL UNIQUE,",
    "    Email          VARCHAR(100) NOT NULL UNIQUE,",
    "    Password_Hash  VARCHAR(255) NOT NULL,",
    "    Created_At     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,",
    "    CONSTRAINT chk_app_user_email CHECK (Email LIKE '%_@_%._%')",
    ");",
])
para("Passwords are never stored as plain text. They are stored as bcrypt hashes using PHP's "
     "password_hash() and checked at login with password_verify().")

heading("Features")
features = [
    ("1. User Registration: ", "a new user enters a username, email and password (entered twice). The server "
     "checks that the username is 3-30 letters, numbers or underscores, that the email is valid, that the "
     "password has at least 8 characters, and that the username and email are not already registered "
     "(Figures 6.1-6.4)."),
    ("2. User Login: ", "a registered user logs in with their username or email and password. A wrong password "
     "shows an error; a correct one starts a session and opens the product management page (Figures 6.5-6.7)."),
    ("3. Product Management Page: ", "available only after login. Opening it without logging in redirects to "
     "the login page (Figure 6.16)."),
    ("4. CRUD operations on the PRODUCT table:", ""),
]
for label, value in features:
    rich([(label, True), (value, False)], space_after=3)
for label, value in [
    ("Create: ", "add a new product with its ID, name, brand, price, stock quantity, availability status, "
     "category, supplier and description (INSERT INTO PRODUCT; Figures 6.8-6.9)."),
    ("Read: ", "view all products with their category and supplier names, search by name or brand and "
     "filter by category (SELECT ... JOIN CATEGORY, SUPPLIER; Figures 6.7 and 6.12)."),
    ("Update: ", "edit an existing product's details (UPDATE PRODUCT ... WHERE Product_ID = ?; "
     "Figures 6.10-6.11)."),
    ("Delete: ", "remove a product after a confirmation prompt (DELETE FROM PRODUCT WHERE Product_ID = ?; "
     "Figure 6.13). A product that appears in existing orders cannot be deleted, because the foreign key "
     "fk_od_product in ORDER_DETAIL restricts it; the page explains this instead of failing (Figure 6.14)."),
]:
    rich([(label, True), (value, False)], indent=0.4, space_after=3)
rich([("5. Logout: ", True), ("ends the session (Figure 6.15).", False)], space_after=6)

heading("Security measures")
for label, value in [
    ("SQL injection: ", "every query uses PDO prepared statements with bound parameters."),
    ("Password storage: ", "bcrypt hashes only (password_hash / password_verify)."),
    ("Cross-site scripting (XSS): ", "all data shown on pages is escaped with htmlspecialchars()."),
    ("Forged form submissions (CSRF): ", "every form that changes data carries a secret token that the server checks."),
    ("Sessions: ", "the session ID is regenerated at login; pages that change data require a logged-in user."),
]:
    rich([(label, True), (value, False)], indent=0.25, space_after=2)

heading("How to run")
for step in [
    "1. Start Apache and MySQL from the XAMPP Control Panel.",
    "2. In phpMyAdmin (http://localhost/phpmyadmin), import database/01_schema_and_data.sql. It creates "
    "ecommerce_db with all tables, data, triggers and APP_USER.",
    "3. Place the app folder in C:\\xampp\\htdocs as ecommerce.",
    "4. Open http://localhost/ecommerce in a browser (add Apache's port if it is not 80, for example "
    "http://localhost:3000/ecommerce).",
    "5. Register an account, log in, and manage products. New accounts appear in the APP_USER table in "
    "phpMyAdmin, with hashed passwords.",
]:
    para(step, indent=0.25, space_after=2)

# ---------------------------------------------------------------- screenshots
heading("Snapshots of the web application", space_before=14)
captions = [
    ("01_register_page.png", "Registration page"),
    ("02_register_validation_errors.png", "Registration with invalid input: the server lists every problem"),
    ("03_register_filled.png", "Registration form filled with valid data"),
    ("04_register_success.png", "Account created; the user is sent to the login page"),
    ("05_login_failed.png", "Login rejected because of a wrong password"),
    ("06_login_filled.png", "Login form with valid credentials"),
    ("07_products_list.png", "Product management page after login (Read: all products from the PRODUCT table)"),
    ("08_add_product_form.png", "Create: form for adding a new product"),
    ("09_product_added.png", "Create: product 9 added and shown in the list"),
    ("10_edit_product_form.png", "Update: editing product 9"),
    ("11_product_updated.png", "Update: product 9 updated (new name, price and stock)"),
    ("12_search_products.png", "Read: searching products by name or brand"),
    ("13_product_deleted.png", "Delete: product 9 deleted after confirmation"),
    ("14_delete_blocked_by_orders.png", "Delete blocked: product 1 appears in existing orders (foreign key from ORDER_DETAIL)"),
    ("15_logged_out.png", "Logout"),
    ("16_protected_page_requires_login.png", "Opening the product page without logging in redirects to the login page"),
]
for i, (file, caption) in enumerate(captions, start=1):
    pic = para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2, keep_next=True)
    pic.paragraph_format.space_before = Pt(10)
    pic.add_run().add_picture(str(SHOTS / file), width=Inches(6.0))
    para(f"Figure 6.{i}: {caption}", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)

doc.save(str(OUT))
print("saved", OUT)
