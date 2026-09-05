import sqlite3 as sql
from flask import jsonify


def connect():
        conn = sql.connect("cars.db")
        cmd = conn.cursor()
        return conn , cmd

def cars():
        conn , cmd = connect()
        cmd.execute(" SELECT Car_ID, Brand, Model, Year, Fuel_Type, Status, Price FROM cars ")
        data = cmd.fetchall()
        cmd.close()
        
        return jsonify(data)

def employees():
        conn , cmd = connect()
        cmd.execute(" SELECT * FROM employees ")
        data = cmd.fetchall()
        cmd.close()
        
        return jsonify(data)


def customers():
        conn , cmd = connect()
        cmd.execute(" SELECT Customer_ID, Name, Phone, Email, Driving_License FROM customer ")
        data = cmd.fetchall()
        conn.close()
        
        return jsonify(data)

def bookings():
        conn , cmd = connect()
        cmd.execute(" SELECT * FROM booking ")
        data = cmd.fetchall()
        conn.close()
        
        return jsonify(data)

def payments():
        conn , cmd = connect()
        cmd.execute(" SELECT * FROM payment ")
        data = cmd.fetchall()
        conn.close()
        
        return jsonify(data)
    
def select_data():
    
    conn , cmd = connect()
    
    cmd.execute(""" SELECT
    c.Name,
    ca.Brand,
    ca.Model,
    ca.Fuel_Type,
    b.Booking_Date,
    b.Booking_Status,
    p.Amount,
    p.Payment_Method,
    p.Payment_Status,
    e.Emp_Name

    FROM booking b

    LEFT JOIN customer c
    ON b.Customer_ID = c.Customer_ID

    LEFT JOIN cars ca
    ON b.Car_ID = ca.Car_ID

    LEFT JOIN employees e
    ON b.Employee_ID = e.Employee_ID

    LEFT JOIN payment p
    ON b.Booking_ID = p.Booking_ID; """)

    data = cmd.fetchall()
    
    return jsonify(data)

def total_vehicles():
    conn , cmd = connect()
    cmd.execute(" SELECT COUNT(*) FROM cars ")
    total = cmd.fetchone()[0]
    conn.close()
    
    return jsonify({"total_vehicles": total})

def user_cars(user_id):
    conn, cmd = connect()
    if not user_id:
        conn.close()
        return jsonify([])

    cmd.execute("""
        SELECT
            ca.Brand,
            ca.Model,
            ca.Year,
            ca.Fuel_Type,
            ca.Status,
            b.Booking_Date,
            b.Total_Amount,
            b.Booking_Status,
            COALESCE(p.Payment_Method, 'Pending'),
            COALESCE(p.Payment_Status, 'Unpaid'),
            COALESCE(e.Emp_Name, 'Assigned Agent')
        FROM booking b
        JOIN customer c ON b.Customer_ID = c.Customer_ID
        JOIN cars ca ON b.Car_ID = ca.Car_ID
        LEFT JOIN payment p ON b.Booking_ID = p.Booking_ID
        LEFT JOIN employees e ON b.Employee_ID = e.Employee_ID
        WHERE c.User_ID = ?
        ORDER BY b.Booking_Date DESC
    """, (user_id,))
    
    data = cmd.fetchall()
    conn.close()
    return jsonify(data)

def showroom_metrics():
    conn, cmd = connect()
    
    # Total cars
    cmd.execute("SELECT COUNT(*) FROM cars")
    total_cars = cmd.fetchone()[0]
    
    # Available cars
    cmd.execute("SELECT COUNT(*) FROM cars WHERE LOWER(Status) = 'available'")
    available_cars = cmd.fetchone()[0]
    
    # Sold cars
    cmd.execute("SELECT COUNT(*) FROM cars WHERE LOWER(Status) = 'sold'")
    sold_cars = cmd.fetchone()[0]
    
    # Total bookings
    cmd.execute("SELECT COUNT(*) FROM booking")
    total_bookings = cmd.fetchone()[0]
    
    # Total revenue
    cmd.execute("SELECT COALESCE(SUM(Amount), 0) FROM payment WHERE LOWER(Payment_Status) = 'completed'")
    total_revenue = cmd.fetchone()[0]
    
    conn.close()
    return jsonify({
        "total_cars": total_cars,
        "available_cars": available_cars,
        "sold_cars": sold_cars,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue
    })


