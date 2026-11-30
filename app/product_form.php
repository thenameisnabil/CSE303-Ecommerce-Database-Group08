<?php
require_once __DIR__ . '/includes/auth.php';
require_login();

// CREATE (no id) and UPDATE (?id=...) share this form.
$editId = isset($_GET['id']) ? (int) $_GET['id'] : 0;
$isEdit = $editId > 0;
$statuses = ['Available', 'Out of Stock', 'Discontinued'];

$categories = db()->query('SELECT Category_ID, Category_Name FROM CATEGORY ORDER BY Category_Name')->fetchAll();
$suppliers  = db()->query('SELECT Supplier_ID, Company_Name FROM SUPPLIER ORDER BY Company_Name')->fetchAll();

if ($isEdit) {
    $stmt = db()->prepare('SELECT * FROM PRODUCT WHERE Product_ID = ?');
    $stmt->execute([$editId]);
    $product = $stmt->fetch();
    if (!$product) {
        flash('error', "Product $editId does not exist.");
        redirect('products.php');
    }
} else {
    $nextId = (int) db()->query('SELECT COALESCE(MAX(Product_ID), 0) + 1 FROM PRODUCT')->fetchColumn();
    $product = [
        'Product_ID' => $nextId, 'Product_Name' => '', 'Brand' => '', 'Price' => '',
        'Stock_Quantity' => 0, 'Description' => '', 'Availability_Status' => 'Available',
        'Category_ID' => '', 'Supplier_ID' => '',
    ];
}

$errors = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    check_csrf();
    $product = [
        'Product_ID'          => $isEdit ? $editId : trim($_POST['Product_ID'] ?? ''),
        'Product_Name'        => trim($_POST['Product_Name'] ?? ''),
        'Brand'               => trim($_POST['Brand'] ?? ''),
        'Price'               => trim($_POST['Price'] ?? ''),
        'Stock_Quantity'      => trim($_POST['Stock_Quantity'] ?? ''),
        'Description'         => trim($_POST['Description'] ?? ''),
        'Availability_Status' => $_POST['Availability_Status'] ?? '',
        'Category_ID'         => $_POST['Category_ID'] ?? '',
        'Supplier_ID'         => $_POST['Supplier_ID'] ?? '',
    ];

    // Same rules as the table's constraints (Task 1 domains).
    if (!ctype_digit((string) $product['Product_ID']) || (int) $product['Product_ID'] <= 0) {
        $errors[] = 'Product ID must be a positive whole number.';
    }
    if ($product['Product_Name'] === '' || mb_strlen($product['Product_Name']) > 100) {
        $errors[] = 'Product name is required (max 100 characters).';
    }
    if (mb_strlen($product['Brand']) > 50) {
        $errors[] = 'Brand can be at most 50 characters.';
    }
    if (!is_numeric($product['Price']) || (float) $product['Price'] <= 0 || (float) $product['Price'] >= 100000000) {
        $errors[] = 'Price must be a number greater than 0.';
    }
    if (!ctype_digit((string) $product['Stock_Quantity'])) {
        $errors[] = 'Stock quantity must be 0 or a positive whole number.';
    }
    if (!in_array($product['Availability_Status'], $statuses, true)) {
        $errors[] = 'Choose a valid availability status.';
    }
    if (!in_array((int) $product['Category_ID'], array_map('intval', array_column($categories, 'Category_ID')), true)) {
        $errors[] = 'Choose a category.';
    }
    if (!in_array((int) $product['Supplier_ID'], array_map('intval', array_column($suppliers, 'Supplier_ID')), true)) {
        $errors[] = 'Choose a supplier.';
    }

    if (!$errors && !$isEdit) {
        $stmt = db()->prepare('SELECT 1 FROM PRODUCT WHERE Product_ID = ?');
        $stmt->execute([(int) $product['Product_ID']]);
        if ($stmt->fetch()) {
            $errors[] = 'A product with ID ' . (int) $product['Product_ID'] . ' already exists.';
        }
    }

    if (!$errors) {
        $values = [
            $product['Product_Name'],
            $product['Brand'] === '' ? null : $product['Brand'],
            round((float) $product['Price'], 2),
            (int) $product['Stock_Quantity'],
            $product['Description'] === '' ? null : $product['Description'],
            $product['Availability_Status'],
            (int) $product['Category_ID'],
            (int) $product['Supplier_ID'],
            (int) $product['Product_ID'],
        ];
        try {
            if ($isEdit) {
                $stmt = db()->prepare('UPDATE PRODUCT
                    SET Product_Name = ?, Brand = ?, Price = ?, Stock_Quantity = ?, Description = ?,
                        Availability_Status = ?, Category_ID = ?, Supplier_ID = ?
                    WHERE Product_ID = ?');
                $stmt->execute($values);
                flash('success', 'Product ' . (int) $product['Product_ID'] . ' (' . $product['Product_Name'] . ') was updated.');
            } else {
                $stmt = db()->prepare('INSERT INTO PRODUCT
                    (Product_Name, Brand, Price, Stock_Quantity, Description,
                     Availability_Status, Category_ID, Supplier_ID, Product_ID)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)');
                $stmt->execute($values);
                flash('success', 'Product ' . (int) $product['Product_ID'] . ' (' . $product['Product_Name'] . ') was added.');
            }
            redirect('products.php');
        } catch (PDOException $ex) {
            $errors[] = 'The database rejected this product: ' . ($ex->errorInfo[2] ?? $ex->getMessage());
        }
    }
}

$pageTitle = $isEdit ? 'Edit Product' : 'Add Product';
$mainClass = 'medium';
require __DIR__ . '/includes/header.php';
?>
<section class="card">
    <h1><?= $isEdit ? 'Edit product #' . (int) $editId : 'Add a new product' ?></h1>
    <p class="muted"><?= $isEdit ? 'Change the details and save to update the PRODUCT record.' : 'Fill in the details to insert a new row into the PRODUCT table.' ?></p>

    <?php if ($errors): ?>
        <div class="alert alert-error"><ul><?php foreach ($errors as $err): ?><li><?= e($err) ?></li><?php endforeach; ?></ul></div>
    <?php endif; ?>

    <form method="post" novalidate class="grid-form">
        <?= csrf_field() ?>
        <label>Product ID
            <input type="number" name="Product_ID" min="1" value="<?= e($product['Product_ID']) ?>" <?= $isEdit ? 'readonly' : 'required' ?>>
        </label>
        <label>Product name
            <input type="text" name="Product_Name" maxlength="100" value="<?= e($product['Product_Name']) ?>" required>
        </label>
        <label>Brand
            <input type="text" name="Brand" maxlength="50" value="<?= e($product['Brand']) ?>">
        </label>
        <label>Price (BDT)
            <input type="number" name="Price" min="0.01" step="0.01" value="<?= e($product['Price']) ?>" required>
        </label>
        <label>Stock quantity
            <input type="number" name="Stock_Quantity" min="0" step="1" value="<?= e($product['Stock_Quantity']) ?>" required>
        </label>
        <label>Availability status
            <select name="Availability_Status">
                <?php foreach ($statuses as $s): ?>
                    <option <?= $product['Availability_Status'] === $s ? 'selected' : '' ?>><?= e($s) ?></option>
                <?php endforeach; ?>
            </select>
        </label>
        <label>Category
            <select name="Category_ID" required>
                <option value="">Select a category</option>
                <?php foreach ($categories as $c): ?>
                    <option value="<?= (int) $c['Category_ID'] ?>" <?= (int) $product['Category_ID'] === (int) $c['Category_ID'] ? 'selected' : '' ?>><?= e($c['Category_Name']) ?></option>
                <?php endforeach; ?>
            </select>
        </label>
        <label>Supplier
            <select name="Supplier_ID" required>
                <option value="">Select a supplier</option>
                <?php foreach ($suppliers as $s): ?>
                    <option value="<?= (int) $s['Supplier_ID'] ?>" <?= (int) $product['Supplier_ID'] === (int) $s['Supplier_ID'] ? 'selected' : '' ?>><?= e($s['Company_Name']) ?></option>
                <?php endforeach; ?>
            </select>
        </label>
        <label class="full">Description
            <textarea name="Description" rows="3"><?= e($product['Description']) ?></textarea>
        </label>
        <div class="full form-actions">
            <a href="products.php" class="btn btn-light">Cancel</a>
            <button type="submit" class="btn btn-primary"><?= $isEdit ? 'Save changes' : 'Add product' ?></button>
        </div>
    </form>
</section>
<?php require __DIR__ . '/includes/footer.php'; ?>
