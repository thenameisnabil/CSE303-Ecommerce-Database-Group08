<?php $user = current_user(); ?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title><?= e($pageTitle ?? 'E-Commerce Management System') ?> | E-Commerce Management System</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="topbar">
    <a class="brand" href="<?= $user ? 'products.php' : 'login.php' ?>">E-Commerce Management System</a>
    <nav>
        <?php if ($user): ?>
            <a href="products.php">Products</a>
            <a href="product_form.php">Add Product</a>
            <span class="who">Signed in as <strong><?= e($user['username']) ?></strong></span>
            <form method="post" action="logout.php" class="inline">
                <?= csrf_field() ?>
                <button type="submit" class="link-button">Log out</button>
            </form>
        <?php else: ?>
            <a href="login.php">Log in</a>
            <a href="register.php">Register</a>
        <?php endif; ?>
    </nav>
</header>
<main class="<?= e($mainClass ?? '') ?>">
<?php foreach (take_flashes() as $f): ?>
    <div class="alert alert-<?= e($f['type']) ?>"><?= e($f['message']) ?></div>
<?php endforeach; ?>
