import sqlite3 as sql
from flask import request , jsonify
from SelecT import connect

def insert_cars():
    req = request.get_json()
    conn , cmd = connect()

    cmd.execute("""
    INSERT INTO cars (Brand, Model, Year, Fuel_Type, Status)
    VALUES (?, ?, ?, ?, ?)
    """,
    (
        req["brand"],
        req["model"],
        req["year"],
        req["fuel_type"],
        req["status"]
    ))

    conn.commit()
    conn.close()

    return jsonify({"message" : "Car Added Successfully"})

def insert_customer():
        req = request.get_json()
    
        conn , cmd = connect()
    
        cmd.execute("""
        INSERT INTO customer (Name, Phone, Email, Driving_License)
        VALUES (?, ?, ?, ?)
        """,
        (
            req["name"],
            req["cust_phone"],
            req["email"],
            req["driving_license"]
        ))
    
        conn.commit()
        conn.close()
        return jsonify({"message": "Customer Added Successfully"})

def insert_employee():
        req = request.get_json()
    
        conn , cmd = connect()
    
        cmd.execute("""
        INSERT INTO employees (Emp_Name, Position, Phone, Salary)
        VALUES (?, ?, ?, ?)
        """,
        (
            req["emp_name"],
            req["position"],
            req["emp_phone"],
            req["salary"]
        ))
    
        conn.commit()
        conn.close()
    
        return jsonify({"message": "Employee Added Successfully"})

def insert_booking():
        req = request.get_json()
    
        conn , cmd = connect()
    
        cmd.execute("""
        INSERT INTO booking
        (Car_ID, Customer_ID, Employee_ID, Booking_Date, Total_Amount, Booking_Status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            req["car_id"],
            req["cust_id"],
            req["emp_id"],
            req["book_date"],
            req["book_amount"],
            req["book_status"]
        ))
    
        conn.commit()
        conn.close()
    
        return jsonify({"message": "Booking Added Successfully"})
    
def insert_payment():
        req = request.get_json()
        conn , cmd = connect()
    
        cmd.execute("""
        INSERT INTO payment
        (Booking_ID, Payment_Date, Amount, Payment_Method, Payment_Status)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            req["booking_id"],
            req["payment_date"],
            req["payment_amount"],
            req["payment_method"],
            req["payment_status"]
        ))
    
        conn.commit()
        conn.close()
    
        return jsonify({"message": "Payment Added Successfully"})

