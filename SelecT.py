import sqlite3 as sql
from flask import jsonify


def connect():
        conn = sql.connect("cars.db")
        cmd = conn.cursor()
        return conn , cmd

def cars():
        conn , cmd = connect()
        cmd.execute(" SELECT * FROM cars ")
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
        cmd.execute(" SELECT * FROM customer ")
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

