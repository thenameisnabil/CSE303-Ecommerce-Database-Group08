"""
Draws the ER diagram (Chen notation) for the E-Commerce database as SVG and PNG,
with every attribute's domain, then checks that no shapes or lines overlap.

    python tools/er_diagram/er_diagram.py      -> tools/er_diagram/er_diagram.svg / .png
Rendering to PNG uses Playwright + the installed Microsoft Edge.
"""
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
W, H = 1700, 2400
NAME_PX, DOM_PX = 21, 17
FONT = "Arial, Helvetica, sans-serif"

# ------------------------------------------------------------------ model
ENT_W, ENT_H = 210, 62
REL_W, REL_H = 196, 100

entities = {  # name: (x, y, weak)
    "CATEGORY":     (300, 215, False),
    "SUPPLIER":     (1380, 215, False),
    "PRODUCT":      (850, 640, False),
    "WAREHOUSE":    (300, 1085, False),
    "ORDER_DETAIL": (1400, 1085, True),
    "ORDER":        (850, 1500, False),
    "CUSTOMER":     (330, 1990, False),
    "PAYMENT":      (1380, 1990, False),
}
ENT_LABEL = {"ORDER_DETAIL": "ORDER_DETAIL", "ORDER": "ORDER"}

relationships = {  # name: (x, y, identifying)
    "CLASSIFIES": (575, 428, False),
    "SUPPLIES":   (1125, 428, False),
    "STORED_IN":  (575, 862, False),
    "REFERS_TO":  (1125, 862, False),
    "HAS":        (1125, 1292, True),
    "PLACES":     (590, 1740, False),
    "PAYS_FOR":   (1110, 1740, False),
}

# (relationship, entity, cardinality, total participation?, role)
links = [
    ("CLASSIFIES", "CATEGORY", "1", False, "classifier"),
    ("CLASSIFIES", "PRODUCT", "N", True, "item"),
    ("SUPPLIES", "SUPPLIER", "1", False, "provider"),
    ("SUPPLIES", "PRODUCT", "N", True, "supplied item"),
    ("STORED_IN", "PRODUCT", "M", True, "stored item"),
    ("STORED_IN", "WAREHOUSE", "N", False, "storage site"),
    ("REFERS_TO", "PRODUCT", "1", False, "ordered product"),
    ("REFERS_TO", "ORDER_DETAIL", "N", True, "ordered line"),
    ("HAS", "ORDER", "1", False, "owner order"),
    ("HAS", "ORDER_DETAIL", "N", True, "line item"),
    ("PLACES", "CUSTOMER", "1", False, "buyer"),
    ("PLACES", "ORDER", "N", True, "placed order"),
    ("PAYS_FOR", "ORDER", "1", False, "billed order"),
    ("PAYS_FOR", "PAYMENT", "N", True, "settlement"),
]

# attribute: (owner, name, domain lines, x, y, kind)
# kind: plain | key | partial | derived | multi | composite
A = []
def attr(owner, name, domain, x, y, kind="plain"):
    A.append(dict(owner=owner, name=name, domain=domain, x=x, y=y, kind=kind))

# CATEGORY
attr("CATEGORY", "Category_ID", ["INT > 0"], 120, 95, "key")
attr("CATEGORY", "Category_Name", ["VARCHAR(50), unique"], 520, 85)
attr("CATEGORY", "Description", ["TEXT"], 115, 330)
# SUPPLIER
attr("SUPPLIER", "Supplier_ID", ["INT > 0"], 1590, 125, "key")
attr("SUPPLIER", "Company_Name", ["VARCHAR(100), unique"], 1140, 75)
attr("SUPPLIER", "Contact_Person", ["VARCHAR(100)"], 1390, 55)
attr("SUPPLIER", "Phone_Number", ["VARCHAR(15)"], 1597, 250)
attr("SUPPLIER", "Email", ["VARCHAR(100), unique"], 1565, 370)
attr("SUPPLIER", "Address", ["VARCHAR(255)"], 1345, 395)
# PRODUCT
attr("PRODUCT", "Product_ID", ["INT > 0"], 815, 462, "key")
attr("PRODUCT", "Product_Name", ["VARCHAR(100)"], 545, 575)
attr("PRODUCT", "Price", ["DECIMAL(10,2) > 0"], 545, 705)
attr("PRODUCT", "Brand", ["VARCHAR(50)"], 1155, 575)
attr("PRODUCT", "Stock_Quantity", ["INT >= 0"], 1155, 705)
attr("PRODUCT", "Description", ["TEXT"], 850, 815)
attr("PRODUCT", "Availability_Status", ["ENUM(Available, Out of Stock,", "Discontinued)"], 230, 640)
# STORED_IN relationship attribute
attr("STORED_IN", "Quantity_Stored", ["INT >= 0"], 300, 860)
# WAREHOUSE
attr("WAREHOUSE", "Warehouse_ID", ["INT > 0"], 590, 1010, "key")
attr("WAREHOUSE", "Warehouse_Name", ["VARCHAR(100), unique"], 175, 1215)
attr("WAREHOUSE", "Location", ["VARCHAR(150)"], 445, 1250)
attr("WAREHOUSE", "Storage_Capacity", ["INT > 0"], 135, 985)
# ORDER_DETAIL
attr("ORDER_DETAIL", "Line_No", ["INT > 0"], 1595, 1000, "partial")
attr("ORDER_DETAIL", "Quantity", ["INT > 0"], 1600, 1120)
attr("ORDER_DETAIL", "Unit_Price", ["DECIMAL(10,2) > 0"], 1545, 1235)
attr("ORDER_DETAIL", "Subtotal", ["DECIMAL(12,2)", "= Quantity x Unit_Price"], 1460, 930, "derived")
# ORDER
attr("ORDER", "Order_ID", ["INT > 0"], 850, 1340, "key")
attr("ORDER", "Order_Date", ["DATETIME"], 545, 1430)
attr("ORDER", "Order_Status", ["ENUM(Pending, Processing, Shipped,", "Delivered, Cancelled)"], 400, 1560)
attr("ORDER", "Shipping_Address", ["VARCHAR(255)"], 1165, 1450)
attr("ORDER", "Total_Amount", ["DECIMAL(12,2)", "= sum of Subtotal"], 850, 1705, "derived")
# CUSTOMER
attr("CUSTOMER", "Customer_ID", ["INT > 0"], 100, 1935, "key")
attr("CUSTOMER", "Email", ["VARCHAR(100), unique"], 655, 1935)
attr("CUSTOMER", "Phone_Number", ["VARCHAR(15)"], 665, 2065, "multi")
attr("CUSTOMER", "Registration_Date", ["DATE"], 335, 1850)
attr("CUSTOMER", "Membership_Level", ["ENUM(Bronze, Silver,", "Gold, Platinum)"], 132, 1790)
attr("CUSTOMER", "Full_Name", [], 520, 2195, "composite")
attr("CUSTOMER", "Address", [], 190, 2185, "composite")
attr("Full_Name", "First_Name", ["VARCHAR(50)"], 630, 2325)
attr("Full_Name", "Last_Name", ["VARCHAR(50)"], 805, 2250)
attr("Address", "Street", ["VARCHAR(100)"], 92, 2325)
attr("Address", "City", ["VARCHAR(50)"], 265, 2330)
attr("Address", "Postal_Code", ["VARCHAR(10)"], 445, 2330)
# PAYMENT
attr("PAYMENT", "Payment_ID", ["INT > 0"], 1605, 1920, "key")
attr("PAYMENT", "Payment_Date", ["DATETIME"], 1595, 2040)
attr("PAYMENT", "Amount", ["DECIMAL(12,2) > 0"], 1585, 2165)
attr("PAYMENT", "Tax", ["DECIMAL(10,2) >= 0"], 1365, 2255)
attr("PAYMENT", "Discount", ["DECIMAL(10,2) >= 0"], 1150, 2170)
attr("PAYMENT", "Payment_Method", ["ENUM(Credit Card, Debit Card,", "Mobile Banking, Bank Transfer,", "Cash on Delivery)"], 1485, 1790)
attr("PAYMENT", "Payment_Status", ["ENUM(Pending, Completed,", "Failed, Refunded)"], 1040, 1995)

# ------------------------------------------------------------------ geometry
def text_w(s, px):
    return len(s) * px * 0.56

for a in A:
    widest = max([text_w(a["name"], NAME_PX)] + [text_w(d, DOM_PX) for d in a["domain"]])
    lines = 1 + len(a["domain"])
    a["rx"] = widest / 2 + 26
    a["ry"] = (lines * (NAME_PX + 3)) / 2 + 12

attr_by_name = {}
for a in A:
    attr_by_name.setdefault(a["name"], a)

def owner_pos(owner):
    if owner in entities:
        x, y, _ = entities[owner]; return x, y
    if owner in relationships:
        x, y, _ = relationships[owner]; return x, y
    a = [b for b in A if b["name"] == owner and b["kind"] == "composite"][0]
    return a["x"], a["y"]

def labels():
    """Cardinality and role labels: (text, x, y, half_w, half_h, kind)."""
    out = []
    for rel, ent, card, total, role in links:
        (x1, y1), (x2, y2) = owner_pos(rel), owner_pos(ent)
        L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
        nx, ny = -uy, ux
        if ny > 0 or (abs(ny) < 1e-9 and nx > 0):
            nx, ny = -nx, -ny  # normal pointing upwards
        side = ROLE_SIDE.get((rel, ent), 1)
        cx, cy = x1 + ux * L * 0.58 + nx * 22 * side, y1 + uy * L * 0.58 + ny * 22 * side
        out.append((card, cx, cy, 10, 13, "card"))
        rw = text_w(role, 17) / 2
        t = ROLE_T.get((rel, ent), 0.40)
        rx_, ry_ = x1 + ux * L * t - nx * (16 + rw * abs(nx)) * side, y1 + uy * L * t - ny * (16 + rw * abs(nx)) * side
        out.append((role, rx_, ry_, rw, 10, "role"))
    return out

ROLE_T = {("SUPPLIES", "PRODUCT"): 0.37, ("STORED_IN", "PRODUCT"): 0.2, ("REFERS_TO", "PRODUCT"): 0.2}

ROLE_SIDE = {
    ("SUPPLIES", "SUPPLIER"): -1, ("SUPPLIES", "PRODUCT"): -1,
    ("STORED_IN", "PRODUCT"): -1, ("STORED_IN", "WAREHOUSE"): -1,
    ("REFERS_TO", "PRODUCT"): -1, ("HAS", "ORDER"): -1,
    ("PLACES", "CUSTOMER"): -1, ("PLACES", "ORDER"): -1, ("PAYS_FOR", "ORDER"): -1,
}

# ------------------------------------------------------------------ overlap check
def boxes():
    out = []
    for n, (x, y, _) in entities.items():
        out.append((n, "rect", x, y, ENT_W / 2 + 6, ENT_H / 2 + 6))
    for n, (x, y, _) in relationships.items():
        out.append((n, "diamond", x, y, REL_W / 2, REL_H / 2))
    for a in A:
        out.append((a["owner"] + "." + a["name"], "ellipse", a["x"], a["y"], a["rx"], a["ry"]))
    return out

def inside(shape, px, py, pad=4):
    _, kind, x, y, hw, hh = shape
    dx, dy = abs(px - x), abs(py - y)
    if kind == "rect":
        return dx < hw + pad and dy < hh + pad
    if kind == "diamond":
        return dx / (hw + pad) + dy / (hh + pad) < 1
    return (dx / (hw + pad)) ** 2 + (dy / (hh + pad)) ** 2 < 1

def segments():
    segs = []
    for rel, ent, *_ in links:
        segs.append((rel, ent, owner_pos(rel), owner_pos(ent)))
    for a in A:
        segs.append((a["owner"], a["owner"] + "." + a["name"], owner_pos(a["owner"]), (a["x"], a["y"])))
    return segs

def check():
    problems = []
    bs = boxes()
    # shape vs shape (sampled boundary points)
    for i, s in enumerate(bs):
        for t in bs[i + 1:]:
            if abs(s[2] - t[2]) > s[4] + t[4] + 10 or abs(s[3] - t[3]) > s[5] + t[5] + 10:
                continue
            hit = False
            for k in range(72):
                ang = 2 * math.pi * k / 72
                px, py = s[2] + s[4] * math.cos(ang), s[3] + s[5] * math.sin(ang)
                if inside(t, px, py):
                    hit = True; break
            if hit or inside(t, s[2], s[3]):
                problems.append(f"overlap: {s[0]} / {t[0]}")
    # line vs unrelated shapes
    names = {b[0]: b for b in bs}
    for a_name, b_name, (x1, y1), (x2, y2) in segments():
        ends = {a_name, b_name, a_name.split(".")[-1]}
        for s in bs:
            if s[0] in ends or s[0].split(".")[-1] in ends and s[1] == "ellipse" and s[0] == b_name:
                continue
            if s[0] == b_name or s[0] == a_name:
                continue
            # composite owner ellipse is an endpoint for its children
            if s[1] == "ellipse" and s[0].split(".")[-1] == a_name:
                continue
            for k in range(1, 60):
                t = k / 60
                if inside(s, x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, pad=2):
                    problems.append(f"line {a_name}->{b_name} crosses {s[0]}"); break
    for s in bs:
        if s[2] - s[4] < 4 or s[2] + s[4] > W - 4 or s[3] - s[5] < 4 or s[3] + s[5] > H - 4:
            problems.append(f"outside canvas: {s[0]}")
    # labels vs shapes and vs lines
    segs = segments()
    for text, lx, ly, hw, hh, kind in labels():
        corners = [(lx + dx * hw, ly + dy * hh) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        for s in bs:
            if any(inside(s, px, py, pad=3) for px, py in corners):
                problems.append(f"label '{text}' on {s[0]}")
        for a_name, b_name, (x1, y1), (x2, y2) in segs:
            for k in range(1, 80):
                t = k / 80
                px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                if abs(px - lx) < hw + 2 and abs(py - ly) < hh + 2:
                    problems.append(f"label '{text}' on line {a_name}->{b_name}"); break
    return problems

# ------------------------------------------------------------------ SVG
def svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    # attribute lines
    for a in A:
        ox, oy = owner_pos(a["owner"])
        o.append(f'<line x1="{ox}" y1="{oy}" x2="{a["x"]}" y2="{a["y"]}" stroke="#000" stroke-width="2"/>')
    # relationship lines (double for total participation)
    for rel, ent, card, total, role in links:
        (x1, y1), (x2, y2) = owner_pos(rel), owner_pos(ent)
        if total:
            L = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1) / L * 4, (x2 - x1) / L * 4
            for s in (1, -1):
                o.append(f'<line x1="{x1 + s*nx:.1f}" y1="{y1 + s*ny:.1f}" x2="{x2 + s*nx:.1f}" y2="{y2 + s*ny:.1f}" stroke="#000" stroke-width="2"/>')
        else:
            o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="2"/>')
    # entities
    for n, (x, y, weak) in entities.items():
        o.append(f'<rect x="{x-ENT_W/2}" y="{y-ENT_H/2}" width="{ENT_W}" height="{ENT_H}" fill="#fff" stroke="#000" stroke-width="2.5"/>')
        if weak:
            o.append(f'<rect x="{x-ENT_W/2+7}" y="{y-ENT_H/2+7}" width="{ENT_W-14}" height="{ENT_H-14}" fill="none" stroke="#000" stroke-width="2"/>')
        o.append(f'<text x="{x}" y="{y+8}" font-size="23" font-weight="bold" text-anchor="middle">{escape(ENT_LABEL.get(n, n))}</text>')
    # relationships
    for n, (x, y, ident) in relationships.items():
        pts = lambda s: f"{x},{y-REL_H/2+s} {x+REL_W/2-s*2},{y} {x},{y+REL_H/2-s} {x-REL_W/2+s*2},{y}"
        o.append(f'<polygon points="{pts(0)}" fill="#fff" stroke="#000" stroke-width="2.5"/>')
        if ident:
            o.append(f'<polygon points="{pts(9)}" fill="none" stroke="#000" stroke-width="2"/>')
        o.append(f'<text x="{x}" y="{y+7}" font-size="19" font-weight="bold" text-anchor="middle">{escape(n)}</text>')
    # cardinalities and roles (placed along the line, close to the entity)
    for text, lx, ly, hw, hh, kind in labels():
        if kind == "card":
            o.append(f'<text x="{lx:.0f}" y="{ly+9:.0f}" font-size="25" font-weight="bold" text-anchor="middle">{escape(text)}</text>')
        else:
            o.append(f'<text x="{lx:.0f}" y="{ly+6:.0f}" font-size="17" font-style="italic" text-anchor="middle">{escape(text)}</text>')
    # attributes
    for a in A:
        x, y, rx, ry = a["x"], a["y"], a["rx"], a["ry"]
        dash = ' stroke-dasharray="8,5"' if a["kind"] == "derived" else ""
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx:.0f}" ry="{ry:.0f}" fill="#fff" stroke="#000" stroke-width="2"{dash}/>')
        if a["kind"] == "multi":
            o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx-7:.0f}" ry="{ry-7:.0f}" fill="none" stroke="#000" stroke-width="2"/>')
        lines = [a["name"]] + a["domain"]
        step = NAME_PX + 3
        top = y - (len(lines) - 1) * step / 2 + 7
        for i, line in enumerate(lines):
            if i == 0:
                deco = ""
                if a["kind"] == "key":
                    deco = ' text-decoration="underline"'
                o.append(f'<text x="{x}" y="{top:.0f}" font-size="{NAME_PX}" font-weight="bold" text-anchor="middle"{deco}>{escape(line)}</text>')
                if a["kind"] == "partial":
                    w = text_w(line, NAME_PX) * 0.98
                    o.append(f'<line x1="{x-w/2:.0f}" y1="{top+4:.0f}" x2="{x+w/2:.0f}" y2="{top+4:.0f}" stroke="#000" stroke-width="1.6" stroke-dasharray="5,4"/>')
            else:
                o.append(f'<text x="{x}" y="{top + i*step:.0f}" font-size="{DOM_PX}" text-anchor="middle">{escape(line)}</text>')
    o.append("</svg>")
    return "\n".join(o)


LW, LH = 1700, 300

def legend_svg():
    """Notation key in the same style as the diagram."""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{LW}" height="{LH}" viewBox="0 0 {LW} {LH}" font-family="{FONT}">',
         f'<rect width="{LW}" height="{LH}" fill="#fff"/>']
    def cap(x, y, t):
        o.append(f'<text x="{x}" y="{y}" font-size="19" text-anchor="middle">{escape(t)}</text>')
    def ell(x, y, label, kind="plain", rx=95, ry=30):
        dash = ' stroke-dasharray="8,5"' if kind == "derived" else ""
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" stroke="#000" stroke-width="2"{dash}/>')
        if kind == "multi":
            o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx-7}" ry="{ry-7}" fill="none" stroke="#000" stroke-width="2"/>')
        deco = ' text-decoration="underline"' if kind == "key" else ""
        o.append(f'<text x="{x}" y="{y+7}" font-size="20" font-weight="bold" text-anchor="middle"{deco}>{escape(label)}</text>')
        if kind == "partial":
            w = text_w(label, 20)
            o.append(f'<line x1="{x-w/2:.0f}" y1="{y+11}" x2="{x+w/2:.0f}" y2="{y+11}" stroke="#000" stroke-width="1.6" stroke-dasharray="5,4"/>')
    # row 1
    y = 60
    o.append(f'<rect x="40" y="{y-28}" width="170" height="56" fill="#fff" stroke="#000" stroke-width="2.5"/>')
    o.append(f'<text x="125" y="{y+7}" font-size="20" font-weight="bold" text-anchor="middle">ENTITY</text>'); cap(125, y + 60, "Entity")
    o.append(f'<rect x="250" y="{y-28}" width="170" height="56" fill="#fff" stroke="#000" stroke-width="2.5"/>')
    o.append(f'<rect x="257" y="{y-21}" width="156" height="42" fill="none" stroke="#000" stroke-width="2"/>')
    o.append(f'<text x="335" y="{y+7}" font-size="20" font-weight="bold" text-anchor="middle">WEAK</text>'); cap(335, y + 60, "Weak entity")
    for cx, ident, label in ((545, False, "Relationship"), (775, True, "Identifying relationship")):
        o.append(f'<polygon points="{cx},{y-38} {cx+85},{y} {cx},{y+38} {cx-85},{y}" fill="#fff" stroke="#000" stroke-width="2.5"/>')
        if ident:
            o.append(f'<polygon points="{cx},{y-29} {cx+67},{y} {cx},{y+29} {cx-67},{y}" fill="none" stroke="#000" stroke-width="2"/>')
        cap(cx, y + 60, label)
    ell(1000, y, "Attribute"); cap(1000, y + 60, "Attribute (name + domain)")
    ell(1230, y, "Key_Attr", "key"); cap(1230, y + 60, "Primary key")
    ell(1460, y, "Partial_Key", "partial", rx=105); cap(1460, y + 60, "Partial key (weak entity)")
    # row 2
    y = 210
    ell(130, y, "Derived", "derived"); cap(130, y + 60, "Derived attribute")
    ell(360, y, "Multivalued", "multi", rx=105); cap(360, y + 60, "Multivalued attribute")
    ell(590, y - 12, "Composite", rx=90, ry=26)
    o.append(f'<line x1="545" y1="{y+10}" x2="520" y2="{y+35}" stroke="#000" stroke-width="2"/><line x1="635" y1="{y+10}" x2="660" y2="{y+35}" stroke="#000" stroke-width="2"/>')
    cap(590, y + 60, "Composite attribute")
    o.append(f'<line x1="790" y1="{y-5}" x2="960" y2="{y-5}" stroke="#000" stroke-width="2"/><line x1="790" y1="{y+3}" x2="960" y2="{y+3}" stroke="#000" stroke-width="2"/>')
    cap(875, y + 60, "Total participation")
    o.append(f'<line x1="1030" y1="{y}" x2="1200" y2="{y}" stroke="#000" stroke-width="2"/>')
    cap(1115, y + 60, "Partial participation")
    o.append(f'<text x="1450" y="{y-10}" font-size="21" font-weight="bold" text-anchor="middle">1 / N / M = cardinality</text>')
    o.append(f'<text x="1450" y="{y+25}" font-size="19" font-style="italic" text-anchor="middle">italic text on a line = role</text>')
    o.append("</svg>")
    return "\n".join(o)


def render(svg_name, png_name, w, h):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1.5)
        pg.goto((HERE / svg_name).as_uri())
        pg.screenshot(path=str(HERE / png_name))
        b.close()


if __name__ == "__main__":
    problems = check()
    for p in problems:
        print(p)
    print(len(problems), "problems")
    (HERE / "er_diagram.svg").write_text(svg(), encoding="utf-8")
    (HERE / "er_legend.svg").write_text(legend_svg(), encoding="utf-8")
    if "--png" in sys.argv:
        render("er_diagram.svg", "er_diagram.png", W, H)
        render("er_legend.svg", "er_legend.png", LW, LH)
        print("png written")
