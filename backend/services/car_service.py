"""Car sales service layer.

Merged from the legacy flat modules (``SelecT.py``, ``insert.py``,
``update.py``, ``delete.py``). Contains all showroom CRUD handlers and
read queries for cars, customers, employees, bookings and payments.
Authentication lives in ``auth/authentication.py``.
"""

from flask import jsonify, request

from database.db_connection import connect


# =========================================================
# SELECT / READ QUERIES
# =========================================================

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

# =========================================================
# INSERT (CREATE)
# =========================================================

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

def get_user_car():
    user_id = request.args.get("user_id", type=int)
    return user_cars(user_id)

# =========================================================
# UPDATE
# =========================================================

def update_cars():
    req = request.get_json(silent=True) or {}
    car_id = req.get("car_id") or request.args.get("car_id")
    if not car_id:
        return jsonify({"success": False, "message": "Car ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        UPDATE cars
        SET Brand = ?, Model = ?, Year = ?, Fuel_Type = ?, Price = ?, Status = ?
        WHERE Car_ID = ?
    """, (
        req.get("brand"),
        req.get("model"),
        req.get("year"),
        req.get("fuel_type"),
        req.get("price"),
        req.get("status"),
        car_id
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Car Updated Successfully"})

def update_customer():
    req = request.get_json(silent=True) or {}
    cust_id = req.get("cust_id") or request.args.get("cust_id")
    if not cust_id:
        return jsonify({"success": False, "message": "Customer ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        UPDATE customer
        SET Name = ?, Phone = ?, Email = ?, Driving_License = ?
        WHERE Customer_ID = ?
    """, (
        req.get("name"),
        req.get("cust_phone"),
        req.get("email"),
        req.get("driving_license"),
        cust_id
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Customer Updated Successfully"})

def update_employee():
    req = request.get_json(silent=True) or {}
    emp_id = req.get("emp_id") or request.args.get("emp_id")
    if not emp_id:
        return jsonify({"success": False, "message": "Employee ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        UPDATE employees
        SET Emp_Name = ?, Position = ?, Phone = ?, Salary = ?
        WHERE Employee_ID = ?
    """, (
        req.get("emp_name"),
        req.get("position"),
        req.get("emp_phone"),
        req.get("salary"),
        emp_id
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Employee Updated Successfully"})

def update_booking():
    req = request.get_json(silent=True) or {}
    booking_id = req.get("booking_id") or request.args.get("booking_id")
    if not booking_id:
        return jsonify({"success": False, "message": "Booking ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        UPDATE booking
        SET Customer_ID = ?, Car_ID = ?, Employee_ID = ?, Booking_Date = ?, Total_Amount = ?, Booking_Status = ?
        WHERE Booking_ID = ?
    """, (
        req.get("cust_id"),
        req.get("car_id"),
        req.get("emp_id"),
        req.get("book_date"),
        req.get("book_amount"),
        req.get("book_status"),
        booking_id
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Booking Updated Successfully"})

def update_payment():
    req = request.get_json(silent=True) or {}
    payment_id = req.get("payment_id") or request.args.get("payment_id")
    if not payment_id:
        return jsonify({"success": False, "message": "Payment ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        UPDATE payment
        SET Booking_ID = ?, Payment_Date = ?, Amount = ?, Payment_Method = ?, Payment_Status = ?
        WHERE Payment_ID = ?
    """, (
        req.get("booking_id"),
        req.get("payment_date"),
        req.get("payment_amount"),
        req.get("payment_method"),
        req.get("payment_status"),
        payment_id
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Payment Updated Successfully"})

# =========================================================
# DELETE
# =========================================================

def delete_cars():
    req = request.get_json(silent=True) or {}
    car_id = req.get("car_id") or request.args.get("car_id")
    if not car_id:
        return jsonify({"success": False, "message": "Car ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("DELETE FROM cars WHERE Car_ID = ?", (car_id,))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Car Deleted Successfully"})

def delete_customer():
    req = request.get_json(silent=True) or {}
    cust_id = req.get("cust_id") or request.args.get("cust_id")
    if not cust_id:
        return jsonify({"success": False, "message": "Customer ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("DELETE FROM customer WHERE Customer_ID = ?", (cust_id,))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Customer Deleted Successfully"})

def delete_employee():
    req = request.get_json(silent=True) or {}
    emp_id = req.get("emp_id") or request.args.get("emp_id")
    if not emp_id:
        return jsonify({"success": False, "message": "Employee ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("DELETE FROM employees WHERE Employee_ID = ?", (emp_id,))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Employee Deleted Successfully"})

def delete_booking():
    req = request.get_json(silent=True) or {}
    booking_id = req.get("booking_id") or request.args.get("booking_id")
    if not booking_id:
        return jsonify({"success": False, "message": "Booking ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("DELETE FROM booking WHERE Booking_ID = ?", (booking_id,))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Booking Deleted Successfully"})

def delete_payment():
    req = request.get_json(silent=True) or {}
    payment_id = req.get("payment_id") or request.args.get("payment_id")
    if not payment_id:
        return jsonify({"success": False, "message": "Payment ID is required"}), 400

    conn, cmd = connect()
    cmd.execute("DELETE FROM payment WHERE Payment_ID = ?", (payment_id,))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Payment Deleted Successfully"})

