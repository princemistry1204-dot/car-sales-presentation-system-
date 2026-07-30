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
        Status TEXT
    )
    """)

    cmd.execute("""
    CREATE TABLE IF NOT EXISTS customer(
        Customer_ID INTEGER PRIMARY KEY AUTOINCREMENT,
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

    conn.commit()
    conn.close()

