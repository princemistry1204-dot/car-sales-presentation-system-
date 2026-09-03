import sqlite3 as sql

def create_tables():
    conn = sql.connect('cars.db')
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
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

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

