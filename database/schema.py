import sqlite3 as sql

from database.db_connection import DB_PATH


def create_tables():
    conn = sql.connect(str(DB_PATH))
    cmd = conn.cursor()

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS cars(
        Car_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Brand TEXT,
        Model TEXT,
        Year INTEGER,
        Fuel_Type TEXT,
        Price REAL,
        Status TEXT
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS customer(
        Customer_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        User_ID INTEGER,
        Name TEXT,
        Phone TEXT,
        Email TEXT,
        Driving_License TEXT
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS employees(
        Employee_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Emp_Name TEXT,
        Position TEXT,
        Phone TEXT,
        Salary REAL
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS booking(
        Booking_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Customer_ID INTEGER,
        Car_ID INTEGER,
        Employee_ID INTEGER,
        Booking_Date TEXT,
        Total_Amount REAL,
        Booking_Status TEXT
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS payment(
        Payment_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Booking_ID INTEGER,
        Payment_Date TEXT,
        Amount REAL,
        Payment_Method TEXT,
        Payment_Status TEXT
    )
    """)
    
    cmd.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            google_id TEXT,
            first_name TEXT,
            last_name TEXT
        )
    """)

    # =========================================================
    # MARKETPLACE TABLES (user-to-user vehicle listings)
    # =========================================================
    cmd.execute("""
    CREATE TABLE IF NOT EXISTS vehicle_listings (
        Listing_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Seller_ID INTEGER NOT NULL,
        Brand TEXT NOT NULL,
        Model TEXT NOT NULL,
        Variant TEXT,
        Year INTEGER NOT NULL,
        Expected_Price REAL NOT NULL,
        Original_Price REAL,
        Kilometres_Driven INTEGER DEFAULT 0,
        Fuel_Type TEXT,
        Transmission TEXT,
        Engine_CC INTEGER,
        Owners INTEGER DEFAULT 1,
        Registration_Location TEXT,
        Condition TEXT,
        Exterior_Condition TEXT,
        Interior_Condition TEXT,
        Scratches TEXT,
        Dents TEXT,
        Tyre_Condition TEXT,
        Engine_Condition TEXT,
        Accident_History TEXT,
        Service_History TEXT,
        Description TEXT,
        Contact_Phone TEXT,
        Status TEXT NOT NULL DEFAULT 'Active',
        Created_At TEXT,
        Updated_At TEXT,
        FOREIGN KEY (Seller_ID) REFERENCES users(id)
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS listing_images (
        Image_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Listing_ID INTEGER NOT NULL,
        Image_Path TEXT NOT NULL,
        Uploaded_At TEXT,
        FOREIGN KEY (Listing_ID) REFERENCES vehicle_listings(Listing_ID) ON DELETE CASCADE
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS buyer_enquiries (
        Enquiry_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Listing_ID INTEGER NOT NULL,
        Buyer_ID INTEGER NOT NULL,
        Seller_ID INTEGER NOT NULL,
        Message TEXT,
        Status TEXT NOT NULL DEFAULT 'New',
        Created_At TEXT,
        Updated_At TEXT,
        FOREIGN KEY (Listing_ID) REFERENCES vehicle_listings(Listing_ID) ON DELETE CASCADE,
        FOREIGN KEY (Buyer_ID) REFERENCES users(id),
        FOREIGN KEY (Seller_ID) REFERENCES users(id),
        UNIQUE (Listing_ID, Buyer_ID)
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        Notification_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        User_ID INTEGER NOT NULL,
        Message TEXT NOT NULL,
        Notification_Type TEXT,
        Is_Read INTEGER NOT NULL DEFAULT 0,
        Created_At TEXT,
        FOREIGN KEY (User_ID) REFERENCES users(id)
    )
    """)

    # Indexes for marketplace lookups
    for idx_sql in [
        "CREATE INDEX IF NOT EXISTS idx_listings_seller ON vehicle_listings(Seller_ID)",
        "CREATE INDEX IF NOT EXISTS idx_listings_status ON vehicle_listings(Status)",
        "CREATE INDEX IF NOT EXISTS idx_listings_brand ON vehicle_listings(Brand)",
        "CREATE INDEX IF NOT EXISTS idx_images_listing ON listing_images(Listing_ID)",
        "CREATE INDEX IF NOT EXISTS idx_enquiries_seller ON buyer_enquiries(Seller_ID)",
        "CREATE INDEX IF NOT EXISTS idx_enquiries_buyer ON buyer_enquiries(Buyer_ID)",
        "CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(User_ID)",
    ]:
        cmd.execute(idx_sql)

    # Migrate older databases that were created before the marketplace tables
    # existed (CREATE TABLE IF NOT EXISTS above already covers fresh installs).

    # Check and add Price column if missing in existing cars table
    cmd.execute("PRAGMA table_info(cars)")
    car_columns = [col[1] for col in cmd.fetchall()]
    if "Price" not in car_columns:
        try:
            cmd.execute("ALTER TABLE cars ADD COLUMN Price REAL DEFAULT 0.0")
        except Exception:
            pass

    # Check and add role column if missing in existing database
    cmd.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cmd.fetchall()]
    if "role" not in columns:
        try:
            cmd.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
        except Exception:
            pass

    # Google Sign-In profile columns (added for existing databases too)
    cmd.execute("PRAGMA table_info(users)")
    user_columns = [col[1] for col in cmd.fetchall()]
    for column, ddl in [
        ("google_id", "ALTER TABLE users ADD COLUMN google_id TEXT"),
        ("first_name", "ALTER TABLE users ADD COLUMN first_name TEXT"),
        ("last_name", "ALTER TABLE users ADD COLUMN last_name TEXT"),
    ]:
        if column not in user_columns:
            try:
                cmd.execute(ddl)
            except Exception:
                pass

    # One Google account maps to at most one user (NULLs are allowed multiple times)
    cmd.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_google_id
        ON users(google_id)
    """)

    # Link each buyer account to its customer record.  Bookings use the
    # customer record, so this makes the buyer's purchase history reliable.
    cmd.execute("PRAGMA table_info(customer)")
    customer_columns = [col[1] for col in cmd.fetchall()]
    if "User_ID" not in customer_columns:
        cmd.execute("ALTER TABLE customer ADD COLUMN User_ID INTEGER")

    # Seed default Admin account if not existing
    import hashlib
    admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
    cmd.execute("SELECT id FROM users WHERE username = 'admin'")
    if not cmd.fetchone():
        cmd.execute("""
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
        """, ("admin", "admin@autodrive.com", admin_pass, "admin"))

    # Seed a demo buyer account if not existing
    buyer_pass = hashlib.sha256("buyer123".encode()).hexdigest()
    cmd.execute("SELECT id FROM users WHERE username = 'buyer'")
    if not cmd.fetchone():
        cmd.execute("""
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
        """, ("buyer", "buyer@example.com", buyer_pass, "user"))

    # Connect existing buyer profiles to their accounts when upgrading an
    # existing database.
    cmd.execute("""
        UPDATE customer
        SET User_ID = (
            SELECT id
            FROM users
            WHERE role = 'user'
              AND (
                  LOWER(users.email) = LOWER(customer.Email)
                  OR LOWER(users.username) = LOWER(customer.Name)
              )
            LIMIT 1
        )
        WHERE User_ID IS NULL
          AND EXISTS (
              SELECT 1
              FROM users
              WHERE role = 'user'
                AND (
                    LOWER(users.email) = LOWER(customer.Email)
                    OR LOWER(users.username) = LOWER(customer.Name)
                )
          )
    """)

    # Seed some initial cars if cars table is empty
    cmd.execute("SELECT COUNT(*) FROM cars")
    if cmd.fetchone()[0] == 0:
        sample_cars = [
            ("Tesla", "Model S Plaid", 2024, "Electric", 139990.0, "Available"),
            ("BMW", "M4 Competition", 2023, "Petrol", 78000.0, "Sold"),
            ("Mercedes-Benz", "AMG GT", 2024, "Petrol", 155000.0, "Available"),
            ("Audi", "RS e-tron GT", 2024, "Electric", 140000.0, "Sold"),
            ("Porsche", "911 Carrera S", 2023, "Petrol", 120000.0, "Available"),
            ("Toyota", "Supra GR", 2023, "Petrol", 55000.0, "Available"),
            ("Ford", "Mustang Mach-E", 2024, "Electric", 45000.0, "Available"),
            ("Hyundai", "Ioniq 5", 2024, "Electric", 42000.0, "Available")
        ]
        cmd.executemany("""
            INSERT INTO cars (Brand, Model, Year, Fuel_Type, Price, Status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_cars)

    # Seed sample customer, employee, booking, payment if customer is empty
    cmd.execute("SELECT COUNT(*) FROM customer")
    if cmd.fetchone()[0] == 0:
        cmd.execute("""
            INSERT INTO customer (Name, Phone, Email, Driving_License)
            VALUES ('buyer', '9876543210', 'buyer@example.com', 'DL-2024-001')
        """)
        cmd.execute("""
            INSERT INTO customer (Name, Phone, Email, Driving_License)
            VALUES ('John Doe', '9812345678', 'john@example.com', 'DL-2024-002')
        """)

    # This second pass also covers customer profiles created by the demo-data
    # setup above.
    cmd.execute("""
        UPDATE customer
        SET User_ID = (
            SELECT id
            FROM users
            WHERE role = 'user'
              AND (
                  LOWER(users.email) = LOWER(customer.Email)
                  OR LOWER(users.username) = LOWER(customer.Name)
              )
            LIMIT 1
        )
        WHERE User_ID IS NULL
          AND EXISTS (
              SELECT 1
              FROM users
              WHERE role = 'user'
                AND (
                    LOWER(users.email) = LOWER(customer.Email)
                    OR LOWER(users.username) = LOWER(customer.Name)
                )
          )
    """)

    cmd.execute("SELECT COUNT(*) FROM employees")
    if cmd.fetchone()[0] == 0:
        cmd.execute("""
            INSERT INTO employees (Emp_Name, Position, Phone, Salary)
            VALUES ('Michael Scott', 'Showroom Manager', '9988776655', 85000)
        """)
        cmd.execute("""
            INSERT INTO employees (Emp_Name, Position, Phone, Salary)
            VALUES ('Jim Halpert', 'Senior Sales Executive', '9988776656', 60000)
        """)

    cmd.execute("SELECT COUNT(*) FROM booking")
    if cmd.fetchone()[0] == 0:
        cmd.execute("""
            INSERT INTO booking (Customer_ID, Car_ID, Employee_ID, Booking_Date, Total_Amount, Booking_Status)
            VALUES (1, 2, 2, '2026-02-15', 82000, 'Confirmed')
        """)
        cmd.execute("""
            INSERT INTO booking (Customer_ID, Car_ID, Employee_ID, Booking_Date, Total_Amount, Booking_Status)
            VALUES (2, 4, 2, '2026-02-20', 104000, 'Delivered')
        """)

    cmd.execute("SELECT COUNT(*) FROM payment")
    if cmd.fetchone()[0] == 0:
        cmd.execute("""
            INSERT INTO payment (Booking_ID, Payment_Date, Amount, Payment_Method, Payment_Status)
            VALUES (1, '2026-02-15', 82000, 'Credit Card', 'Completed')
        """)
        cmd.execute("""
            INSERT INTO payment (Booking_ID, Payment_Date, Amount, Payment_Method, Payment_Status)
            VALUES (2, '2026-02-20', 104000, 'Bank Transfer', 'Completed')
        """)

    conn.commit()
    conn.close()

