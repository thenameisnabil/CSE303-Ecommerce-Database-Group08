<?php
require_once __DIR__ . '/includes/auth.php';
redirect(current_user() ? 'products.php' : 'login.php');
