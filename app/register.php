<?php
require_once __DIR__ . '/includes/auth.php';

if (current_user()) {
    redirect('products.php');
}

$errors = [];
$username = trim($_POST['username'] ?? '');
$email    = trim($_POST['email'] ?? '');

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    check_csrf();
    $password = $_POST['password'] ?? '';
    $confirm  = $_POST['confirm_password'] ?? '';

    if (!preg_match('/^[A-Za-z0-9_]{3,30}$/', $username)) {
        $errors[] = 'Username must be 3-30 characters: letters, numbers or underscore.';
    }
    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 100) {
        $errors[] = 'Enter a valid email address.';
    }
    if (strlen($password) < 8) {
        $errors[] = 'Password must be at least 8 characters.';
    }
    if ($password !== $confirm) {
        $errors[] = 'Passwords do not match.';
    }

    if (!$errors) {
        $stmt = db()->prepare('SELECT Username, Email FROM APP_USER WHERE Username = ? OR Email = ?');
        $stmt->execute([$username, $email]);
        foreach ($stmt->fetchAll() as $row) {
            if (strcasecmp($row['Username'], $username) === 0) {
                $errors[] = 'That username is already taken.';
            }
            if (strcasecmp($row['Email'], $email) === 0) {
                $errors[] = 'An account with that email already exists.';
            }
        }
    }

    if (!$errors) {
        $stmt = db()->prepare('INSERT INTO APP_USER (Username, Email, Password_Hash) VALUES (?, ?, ?)');
        $stmt->execute([$username, $email, password_hash($password, PASSWORD_DEFAULT)]);
        flash('success', 'Account created. You can now log in.');
        redirect('login.php');
    }
}

$pageTitle = 'Register';
$mainClass = 'narrow';
require __DIR__ . '/includes/header.php';
?>
<section class="card">
    <h1>Create an account</h1>
    <p class="muted">Register to manage the product records of ecommerce_db.</p>

    <?php if ($errors): ?>
        <div class="alert alert-error"><ul><?php foreach ($errors as $err): ?><li><?= e($err) ?></li><?php endforeach; ?></ul></div>
    <?php endif; ?>

    <form method="post" novalidate>
        <?= csrf_field() ?>
        <label>Username
            <input type="text" name="username" value="<?= e($username) ?>" maxlength="30" required autofocus>
        </label>
        <label>Email
            <input type="email" name="email" value="<?= e($email) ?>" maxlength="100" required>
        </label>
        <label>Password
            <input type="password" name="password" minlength="8" required>
        </label>
        <label>Confirm password
            <input type="password" name="confirm_password" minlength="8" required>
        </label>
        <button type="submit" class="btn btn-primary btn-block">Register</button>
    </form>
    <p class="switch">Already have an account? <a href="login.php">Log in</a></p>
</section>
<?php require __DIR__ . '/includes/footer.php'; ?>
