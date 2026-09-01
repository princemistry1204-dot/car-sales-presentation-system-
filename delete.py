import sqlite3 as sql
from flask import request, jsonify
from SelecT import connect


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
