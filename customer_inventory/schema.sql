-- ============================================
-- 1. Customers Table
-- ============================================
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    phone TEXT,
    whatsapp TEXT,
    notify_via TEXT NOT NULL,  -- e.g., 'email,whatsapp'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 2. Bookings Table
-- ============================================
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pnr TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    customer_id INTEGER NOT NULL,
    flight_id TEXT NOT NULL,
    flight_date DATE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

-- ============================================
-- 3. Unique Index on Bookings (PNR + Last Name + Flight Info)
-- ============================================
CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_booking
ON bookings (pnr, last_name, flight_id, flight_date);
