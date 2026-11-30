<?php
// Database connection settings.
// Defaults match a fresh XAMPP install (user "root", no password).
// Override with environment variables if your MySQL is set up differently.
return [
    'host'     => getenv('DB_HOST') ?: '127.0.0.1',
    'port'     => getenv('DB_PORT') ?: '3306',
    'database' => getenv('DB_NAME') ?: 'ecommerce_db',
    'user'     => getenv('DB_USER') ?: 'root',
    'password' => getenv('DB_PASS') !== false ? getenv('DB_PASS') : '',
];
