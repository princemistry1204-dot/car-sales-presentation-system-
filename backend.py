import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/add_car", methods=["POST"])
def add_car():
    req = request.get_json()

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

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

    return jsonify({"message": "Car Added Successfully"})

@app.route("/get_cars",methods=["GET"])
def Get_Cars():
    
    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()
    cmd.execute(" SELECT * FROM cars ")
    data = cmd.fetchall()
    cmd.close()
    
    return jsonify(data)

@app.route("/update_cars/<int:car_id>", methods=["PUT"])
def update_cars(car_id):

    req = request.get_json()

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

    cmd.execute("""
    UPDATE cars
    SET Brand = ?, Model = ?, Year = ?, Fuel_Type = ?, Status = ?
    WHERE Car_ID = ?
    """,
    (
        req["brand"],
        req["model"],
        req["year"],
        req["fuel_type"],
        req["status"],
        car_id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Car Updated Successfully"})

    
@app.route("/add_customer", methods=["POST"])
def add_customer():
    req = request.get_json()

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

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

@app.route("/get_customers",methods=["GET"])
def Get_Customers():
    
    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()
    cmd.execute(" SELECT * FROM customer ")
    data = cmd.fetchall()
    conn.close()
    
    return jsonify(data)

@app.route("/update_customer/<int:cust_id>", methods=["PUT"])
def update_customer(cust_id):

    req = request.get_json()
    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

    cmd.execute("""
    UPDATE customer
    SET Name = ?, Phone = ?, Email = ?, Driving_license = ?
    WHERE Customer_ID = ?
    """,
    (
        req["name"],
        req["cust_phone"],
        req["email"],
        req["driving_license"],
        cust_id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Customer Updated Successfully"})


@app.route("/add_employee", methods=["POST"])
def add_employee():
    req = request.get_json()

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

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



@app.route("/add_booking", methods=["POST"])
def add_booking():
    req = request.get_json()

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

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

@app.route("/add_payment", methods=["POST"])
def add_payment():
    req = request.get_json()

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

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

@app.route("/select")
def select_data():

    conn = sqlite3.connect("cars.db")
    cmd = conn.cursor()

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

    
if __name__ == "__main__":
    app.run(debug=True)