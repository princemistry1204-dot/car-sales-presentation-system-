import hashlib
import sqlite3 as sql
from flask import request , jsonify
from SelecT import connect
import SelecT as sel

def insert_cars():
    req = request.get_json()
    conn , cmd = connect()

    cmd.execute("""
    INSERT INTO cars (Brand, Model, Year, Fuel_Type, Price, Status)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    (
        req["brand"],
        req["model"],
        req["year"],
        req["fuel_type"],
        req.get("price", 0.0),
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

def regestration():
    data = request.get_json()
    
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")
    
    if not username or not email or not password:
    
            return jsonify({
                "success": False,
                "message": "All fields are required."
            }), 400
    
    
        # Hash password
    hashed_password = hashlib.sha256(
            password.encode()
        ).hexdigest()
    
    
    try:
    
            conn, cursor = connect()
    
            cursor.execute("""
                INSERT INTO users
                (username, email, password, role)
    
                VALUES (?, ?, ?, ?)
            """, (
                username,
                email,
                hashed_password,
                role
            ))
    
            # Also auto-create a Customer profile for buyers so their purchases are linked
            if role == "user":
                cursor.execute("""
                    INSERT INTO customer
                    (User_ID, Name, Phone, Email, Driving_License)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    cursor.lastrowid,
                    username,
                    "",
                    email,
                    ""
                ))
    
            conn.commit()
    
            conn.close()
    
    
            return jsonify({
                "success": True,
                "message": "Registration successful!"
            })
    
    
    except sql.IntegrityError:
    
            return jsonify({
                "success": False,
                "message": "Username or email already exists."
            }), 409

def Login():
    data = request.get_json()
    
    username = data.get("username")
    password = data.get("password")
    expected_role = data.get("role")  # 'admin' or 'user'
    
    
    if not username or not password:
    
            return jsonify({
                "success": False,
                "message": "Username and password are required."
            }), 400
    
    
    hashed_password = hashlib.sha256(
            password.encode()
        ).hexdigest()
    
    
    conn, cursor = connect()
    
    cursor.execute("""
            SELECT id, username, email, role
            FROM users
            WHERE username = ?
            AND password = ?
        """, (
            username,
            hashed_password
        ))
    
    
    user = cursor.fetchone()
    
    conn.close()
    
    
    if user:
            user_role = user[3] if len(user) > 3 and user[3] else "user"
    
            if expected_role and expected_role.lower() == "admin" and user_role.lower() != "admin":
                return jsonify({
                    "success": False,
                    "message": "Access Denied: This account does not have Administrator privileges."
                }), 403
    
            return jsonify({
                "success": True,
                "message": "Login successful!",
                "user": {
                    "id": user[0],
                    "username": user[1],
                    "email": user[2],
                    "role": user_role
                }
            })
    
    
    return jsonify({
            "success": False,
            "message": "Invalid username or password."
        }), 401
    
def get_user_car():
    user_id = request.args.get("user_id", type=int)
    return sel.user_cars(user_id)

    
