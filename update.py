import sqlite3 as sql
from flask import request, jsonify
from SelecT import connect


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

