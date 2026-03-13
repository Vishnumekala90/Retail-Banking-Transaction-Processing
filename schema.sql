-- Drop tables if they exist (for development)
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS file_logs;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS merchants;
DROP TABLE IF EXISTS categories;

-- Customers table
CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20)
);

-- Accounts table
CREATE TABLE accounts (
    account_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    account_number VARCHAR(50) UNIQUE NOT NULL,
    account_type VARCHAR(20) NOT NULL,
    balance NUMERIC(15,2) NOT NULL
);

-- Categories table
CREATE TABLE categories (
    category_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Merchants table
CREATE TABLE merchants (
    merchant_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category_id VARCHAR(50) NOT NULL REFERENCES categories(category_id) ON DELETE SET NULL
);

-- Transactions table
CREATE TABLE transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,
    account_id VARCHAR(50) NOT NULL REFERENCES accounts(account_id) ON DELETE CASCADE,
    merchant_id VARCHAR(50) NOT NULL REFERENCES merchants(merchant_id) ON DELETE SET NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    amount NUMERIC(15,2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD'
);

-- File processing log
CREATE TABLE file_logs (
    file_id VARCHAR(100) PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    processed_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    record_count INT NOT NULL,
    status VARCHAR(20) NOT NULL
);

-- Indexes for performance
CREATE INDEX idx_transactions_account ON transactions(account_id);
CREATE INDEX idx_transactions_timestamp ON transactions(timestamp);
CREATE INDEX idx_transactions_merchant ON transactions(merchant_id);