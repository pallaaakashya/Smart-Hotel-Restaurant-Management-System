-- Smart Hotel & Restaurant Management System - Database Schema

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin','reception','manager','cashier')),
    full_name TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS restaurant_settings (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    hotel_name TEXT DEFAULT 'Hotel Sri Krishna',
    logo_path TEXT DEFAULT '',
    address TEXT DEFAULT 'Main Road, Your City',
    gst_number TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    email TEXT DEFAULT '',
    footer_text TEXT DEFAULT 'Thank you! Visit again.',
    theme_color TEXT DEFAULT '#4f46e5',
    bill_font TEXT DEFAULT 'Helvetica'
);

CREATE TABLE IF NOT EXISTS room_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_type TEXT UNIQUE NOT NULL,
    price REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT UNIQUE NOT NULL,
    room_type TEXT NOT NULL,
    price REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'available'
        CHECK(status IN ('available','occupied','cleaning','reserved')),
    floor TEXT,
    description TEXT,
    image_path TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    address TEXT,
    aadhar_number TEXT,
    gender TEXT,
    image_path TEXT,
    face_label INTEGER,
    check_in TEXT,
    check_out TEXT,
    guests INTEGER DEFAULT 1,
    purpose TEXT,
    vehicle_number TEXT,
    room_id INTEGER,
    status TEXT DEFAULT 'checked_in' CHECK(status IN ('checked_in','checked_out')),
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY(room_id) REFERENCES rooms(id)
);

CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL DEFAULT 0,
    image_path TEXT,
    available INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_number TEXT,
    waiter TEXT,
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending','cooking','delivered','paid')),
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_item_id INTEGER NOT NULL,
    quantity INTEGER DEFAULT 1,
    price REAL NOT NULL,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(menu_item_id) REFERENCES menu_items(id)
);

CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_number TEXT UNIQUE NOT NULL,
    customer_id INTEGER,
    room_id INTEGER,
    order_id INTEGER,
    room_charge REAL DEFAULT 0,
    food_charge REAL DEFAULT 0,
    extra_bed REAL DEFAULT 0,
    laundry REAL DEFAULT 0,
    service_charge REAL DEFAULT 0,
    parking REAL DEFAULT 0,
    gst_percent REAL DEFAULT 0,
    gst_amount REAL DEFAULT 0,
    discount REAL DEFAULT 0,
    total_before_tax REAL DEFAULT 0,
    grand_total REAL DEFAULT 0,
    advance_paid REAL DEFAULT 0,
    balance REAL DEFAULT 0,
    pdf_path TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY(customer_id) REFERENCES customers(id),
    FOREIGN KEY(room_id) REFERENCES rooms(id),
    FOREIGN KEY(order_id) REFERENCES orders(id)
);

CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT UNIQUE NOT NULL,
    quantity REAL DEFAULT 0,
    unit TEXT DEFAULT 'kg',
    low_stock_threshold REAL DEFAULT 5
);

CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role TEXT,
    phone TEXT,
    salary REAL DEFAULT 0,
    joined_date TEXT
);

CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    status TEXT DEFAULT 'present' CHECK(status IN ('present','absent','leave')),
    FOREIGN KEY(employee_id) REFERENCES employees(id),
    UNIQUE(employee_id, date)
);

INSERT OR IGNORE INTO restaurant_settings (id) VALUES (1);

INSERT OR IGNORE INTO room_prices (room_type, price) VALUES
    ('AC Deluxe', 1800),
    ('Non AC', 1200),
    ('Family Room', 2500),
    ('Suite', 4000),
    ('Luxury', 6000);
