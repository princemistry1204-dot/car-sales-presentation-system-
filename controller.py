import sqlite3
import insert as ins
import SelecT as sel
from flask import Flask

app = Flask(__name__)


@app.route("/add_car", methods=["POST"])
def add_car():
    ins.insert_cars()
@app.route("/get_cars",methods=["GET"])
def Get_Cars():
    return sel.cars()
    
    
@app.route("/add_customer", methods=["POST"])
def add_customer():
    ins.insert_customer()  
@app.route("/get_customers",methods=["GET"])
def Get_Customers():
    return sel.customers()


@app.route("/add_employee", methods=["POST"])
def add_employee():
    ins.insert_employee()
@app.route("/get_employees",methods=["GET"])
def Get_Employees():
    return sel.employees()


@app.route("/add_booking", methods=["POST"])
def add_booking():
    ins.insert_booking()
@app.route("/get_bookings",methods=["GET"])
def Get_Bookings():
    return sel.bookings()


@app.route("/add_payment", methods=["POST"])
def add_payment():
    ins.insert_payment()
@app.route("/get_payments",methods=["GET"])
def Get_Payments():
    return sel.payments()


@app.route("/select")
def select_data():
    return sel.select_data()

@app.route("/total_vehicles")
def total_vehicles():
    return sel.total_vehicles()

    
if __name__ == "__main__":
    app.run(debug=False)