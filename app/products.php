<?php
require_once __DIR__ . '/includes/auth.php';
require_login();

// READ: list all products with their category and supplier, with optional search/filter.
$q        = trim($_GET['q'] ?? '');
$category = (int) ($_GET['category'] ?? 0);

$sql = 'SELECT P.Product_ID, P.Product_Name, P.Brand, P.Price, P.Stock_Quantity,
               P.Availability_Status, C.Category_Name, S.Company_Name
        FROM PRODUCT P
        JOIN CATEGORY C ON P.Category_ID = C.Category_ID
        JOIN SUPPLIER S ON P.Supplier_ID = S.Supplier_ID
        WHERE 1 = 1';
$params = [];
if ($q !== '') {
    $sql .= ' AND (P.Product_Name LIKE ? OR P.Brand LIKE ?)';
    $params[] = "%$q%";
    $params[] = "%$q%";
}
if ($category > 0) {
    $sql .= ' AND P.Category_ID = ?';
    $params[] = $category;
}
$sql .= ' ORDER BY P.Product_ID';

$stmt = db()->prepare($sql);
$stmt->execute($params);
$products = $stmt->fetchAll();

$categories = db()->query('SELECT Category_ID, Category_Name FROM CATEGORY ORDER BY Category_Name')->fetchAll();
$stats = db()->query("SELECT COUNT(*) AS total,
                             COALESCE(SUM(Stock_Quantity), 0) AS units,
                             SUM(Stock_Quantity < 10) AS low_stock
                      FROM PRODUCT")->fetch();

$pageTitle = 'Products';
require __DIR__ . '/includes/header.php';
?>
<div class="page-head">
    <div>
        <h1>Product Management</h1>
        <p class="muted">Create, view, update and delete records in the PRODUCT table.</p>
    </div>
    <a class="btn btn-primary" href="product_form.php">+ Add Product</a>
</div>

<div class="stats">
    <div class="stat"><span><?= (int) $stats['total'] ?></span>Products</div>
    <div class="stat"><span><?= number_format((int) $stats['units']) ?></span>Units in stock</div>
    <div class="stat"><span><?= (int) $stats['low_stock'] ?></span>Low stock (&lt; 10)</div>
</div>

<form method="get" class="filters">
    <input type="search" name="q" value="<?= e($q) ?>" placeholder="Search by name or brand">
    <select name="category">
        <option value="0">All categories</option>
        <?php foreach ($categories as $c): ?>
            <option value="<?= (int) $c['Category_ID'] ?>" <?= $category === (int) $c['Category_ID'] ? 'selected' : '' ?>><?= e($c['Category_Name']) ?></option>
        <?php endforeach; ?>
    </select>
    <button type="submit" class="btn">Filter</button>
    <?php if ($q !== '' || $category > 0): ?><a href="products.php" class="btn btn-light">Clear</a><?php endif; ?>
</form>

<div class="table-wrap">
<table>
    <thead>
    <tr>
        <th>ID</th><th>Product name</th><th>Brand</th><th>Category</th><th>Supplier</th>
        <th class="num">Price (BDT)</th><th class="num">Stock</th><th>Status</th><th>Actions</th>
    </tr>
    </thead>
    <tbody>
    <?php if (!$products): ?>
        <tr><td colspan="9" class="empty">No products found.</td></tr>
    <?php endif; ?>
    <?php foreach ($products as $p): ?>
        <tr>
            <td><?= (int) $p['Product_ID'] ?></td>
            <td><?= e($p['Product_Name']) ?></td>
            <td><?= e($p['Brand']) ?></td>
            <td><?= e($p['Category_Name']) ?></td>
            <td><?= e($p['Company_Name']) ?></td>
            <td class="num"><?= number_format((float) $p['Price'], 2) ?></td>
            <td class="num <?= $p['Stock_Quantity'] < 10 ? 'low' : '' ?>"><?= (int) $p['Stock_Quantity'] ?></td>
            <td><span class="badge badge-<?= e(strtolower(str_replace(' ', '-', $p['Availability_Status']))) ?>"><?= e($p['Availability_Status']) ?></span></td>
            <td class="actions">
                <a class="btn btn-small" href="product_form.php?id=<?= (int) $p['Product_ID'] ?>">Edit</a>
                <form method="post" action="product_delete.php" class="inline"
                      onsubmit="return confirm('Delete product <?= (int) $p['Product_ID'] ?> (<?= e(addslashes($p['Product_Name'])) ?>)? This cannot be undone.');">
                    <?= csrf_field() ?>
                    <input type="hidden" name="id" value="<?= (int) $p['Product_ID'] ?>">
                    <button type="submit" class="btn btn-small btn-danger">Delete</button>
                </form>
            </td>
        </tr>
    <?php endforeach; ?>
    </tbody>
</table>
</div>
<p class="muted small">Showing <?= count($products) ?> of <?= (int) $stats['total'] ?> products.</p>
<?php require __DIR__ . '/includes/footer.php'; ?>
