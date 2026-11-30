<?php
require_once __DIR__ . '/includes/auth.php';
require_login();

// DELETE: only accepts POST with a valid CSRF token.
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    redirect('products.php');
}
check_csrf();

$id = (int) ($_POST['id'] ?? 0);
$stmt = db()->prepare('SELECT Product_Name FROM PRODUCT WHERE Product_ID = ?');
$stmt->execute([$id]);
$name = $stmt->fetchColumn();

if ($name === false) {
    flash('error', "Product $id does not exist.");
    redirect('products.php');
}

try {
    // PRODUCT_WAREHOUSE rows go automatically (ON DELETE CASCADE).
    $stmt = db()->prepare('DELETE FROM PRODUCT WHERE Product_ID = ?');
    $stmt->execute([$id]);
    flash('success', "Product $id ($name) was deleted.");
} catch (PDOException $ex) {
    if (($ex->errorInfo[1] ?? 0) == 1451) {
        // fk_od_product (ON DELETE RESTRICT) protects products that appear in orders.
        flash('error', "Product $id ($name) cannot be deleted because it appears in existing orders (ORDER_DETAIL). "
            . "Set its status to 'Discontinued' instead.");
    } else {
        flash('error', 'Could not delete the product: ' . ($ex->errorInfo[2] ?? $ex->getMessage()));
    }
}
redirect('products.php');
