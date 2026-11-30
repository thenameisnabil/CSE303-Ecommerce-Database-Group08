<?php
require_once __DIR__ . '/includes/auth.php';

if (current_user()) {
    redirect('products.php');
}

$error = '';
$login = trim($_POST['login'] ?? '');

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    check_csrf();
    $password = $_POST['password'] ?? '';

    // Users may sign in with either their username or their email.
    $stmt = db()->prepare('SELECT User_ID, Username, Password_Hash FROM APP_USER WHERE Username = ? OR Email = ? LIMIT 1');
    $stmt->execute([$login, $login]);
    $user = $stmt->fetch();

    if ($user && password_verify($password, $user['Password_Hash'])) {
        session_regenerate_id(true);
        $_SESSION['user'] = ['id' => (int) $user['User_ID'], 'username' => $user['Username']];
        flash('success', 'Welcome back, ' . $user['Username'] . '!');
        redirect('products.php');
    }
    $error = 'Incorrect username/email or password.';
}

$pageTitle = 'Log in';
$mainClass = 'narrow';
require __DIR__ . '/includes/header.php';
?>
<section class="card">
    <h1>Log in</h1>
    <p class="muted">Sign in to open the product management page.</p>

    <?php if ($error): ?>
        <div class="alert alert-error"><?= e($error) ?></div>
    <?php endif; ?>

    <form method="post" novalidate>
        <?= csrf_field() ?>
        <label>Username or email
            <input type="text" name="login" value="<?= e($login) ?>" required autofocus>
        </label>
        <label>Password
            <input type="password" name="password" required>
        </label>
        <button type="submit" class="btn btn-primary btn-block">Log in</button>
    </form>
    <p class="switch">New here? <a href="register.php">Create an account</a></p>
</section>
<?php require __DIR__ . '/includes/footer.php'; ?>
