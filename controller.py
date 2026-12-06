import sqlite3
import insert as ins
import update as upd
import delete as delt
import SelecT as sel
from flask import Flask, jsonify, request
import create as cr
import ml_predictor as mlp
import marketplace as mkt
import price_predictor as pp
import os
from flask import send_from_directory


app = Flask(__name__)
cr.create_tables()

def get_db_connection():
    conn = sqlite3.connect("cars.db")
    return conn

@app.route("/register", methods=["POST"])
def register():
    return ins.regestration()

@app.route("/login", methods=["POST"])
def login():
    return ins.Login()

@app.route("/get_user_cars", methods=["GET"])
def get_user_cars():
    return ins.get_user_car()

@app.route("/get_showroom_metrics", methods=["GET"])
def get_showroom_metrics():
    return sel.showroom_metrics()


# ==========================================
# CARS CRUD
# ==========================================

@app.route("/add_car", methods=["POST"])
def add_car():
    return ins.insert_cars()

@app.route("/get_cars", methods=["GET"])
def Get_Cars():
    return sel.cars()

@app.route("/update_car", methods=["POST", "PUT"])
def update_car():
    return upd.update_cars()

@app.route("/delete_car", methods=["POST", "DELETE"])
def delete_car():
    return delt.delete_cars()


# ==========================================
# CUSTOMER CRUD
# ==========================================

@app.route("/add_customer", methods=["POST"])
def add_customer():
    return ins.insert_customer()

@app.route("/get_customers", methods=["GET"])
def Get_Customers():
    return sel.customers()

@app.route("/update_customer", methods=["POST", "PUT"])
def update_customer():
    return upd.update_customer()

@app.route("/delete_customer", methods=["POST", "DELETE"])
def delete_customer():
    return delt.delete_customer()


# ==========================================
# EMPLOYEES CRUD
# ==========================================

@app.route("/add_employee", methods=["POST"])
def add_employee():
    return ins.insert_employee()

@app.route("/get_employees", methods=["GET"])
def Get_Employees():
    return sel.employees()

@app.route("/update_employee", methods=["POST", "PUT"])
def update_employee():
    return upd.update_employee()

@app.route("/delete_employee", methods=["POST", "DELETE"])
def delete_employee():
    return delt.delete_employee()


# ==========================================
# BOOKING CRUD
# ==========================================

@app.route("/add_booking", methods=["POST"])
def add_booking():
    return ins.insert_booking()

@app.route("/get_bookings", methods=["GET"])
def Get_Bookings():
    return sel.bookings()

@app.route("/update_booking", methods=["POST", "PUT"])
def update_booking():
    return upd.update_booking()

@app.route("/delete_booking", methods=["POST", "DELETE"])
def delete_booking():
    return delt.delete_booking()


# ==========================================
# PAYMENT CRUD
# ==========================================

@app.route("/add_payment", methods=["POST"])
def add_payment():
    return ins.insert_payment()

@app.route("/get_payments", methods=["GET"])
def Get_Payments():
    return sel.payments()

@app.route("/update_payment", methods=["POST", "PUT"])
def update_payment():
    return upd.update_payment()

@app.route("/delete_payment", methods=["POST", "DELETE"])
def delete_payment():
    return delt.delete_payment()


# ==========================================
# SYSTEM METRICS & COMBINED DATA
# ==========================================

@app.route("/predict_all_cars", methods=["GET"])
def predict_all_cars():
    try:
        results = mlp.predict_all_cars_demand()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/predict_sales", methods=["POST"])

def predict_sales():
    try:
        data = request.get_json()
        # Ensure all required fields are present, provide defaults if not
        car_features = {
            "Brand": data.get("brand", "Unknown"),
            "Model": data.get("model", "Unknown"),
            "Year": int(data.get("year", 2024)),
            "Fuel_Type": data.get("fuel_type", "Petrol"),
            "Price": float(data.get("price", 0.0)),
            "historical_bookings": int(data.get("historical_bookings", 0)),
            "cancellations": int(data.get("cancellations", 0)),
            "avg_booking_amount": float(data.get("avg_booking_amount", 0.0))
        }

        prediction_result = mlp.predict_demand(car_features)
        return jsonify(prediction_result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/select")

def select_data():
    return sel.select_data()

@app.route("/total_vehicles")
def total_vehicles():
    return sel.total_vehicles()


# ==========================================
# MARKETPLACE: LISTINGS
# ==========================================

@app.route("/listings", methods=["GET"])
def listings():
    return mkt.get_listings()

@app.route("/my_listings", methods=["GET"])
def my_listings():
    return mkt.get_my_listings()

@app.route("/listing_detail", methods=["GET"])
def listing_detail():
    return mkt.get_listing_detail()

@app.route("/create_listing", methods=["POST"])
def create_listing():
    return mkt.create_listing()

@app.route("/update_listing", methods=["POST", "PUT"])
def update_listing():
    return mkt.update_listing()

@app.route("/delete_listing", methods=["POST", "DELETE"])
def delete_listing():
    return mkt.delete_listing()

@app.route("/set_listing_status", methods=["POST"])
def set_listing_status():
    return mkt.set_listing_status()

@app.route("/admin_moderate_listing", methods=["POST"])
def admin_moderate_listing():
    return mkt.admin_moderate_listing()

@app.route("/listings/<int:listing_id>/images", methods=["POST"])
def upload_listing_images(listing_id):
    # listing_id also accepted via query param fallback inside handler
    return mkt.upload_listing_images()


# ==========================================
# MARKETPLACE: ENQUIRIES & NOTIFICATIONS
# ==========================================

@app.route("/enquiries", methods=["GET"])
def enquiries():
    return mkt.get_enquiries()

@app.route("/create_enquiry", methods=["POST"])
def create_enquiry():
    return mkt.create_enquiry()

@app.route("/update_enquiry_status", methods=["POST"])
def update_enquiry_status():
    return mkt.update_enquiry_status()

@app.route("/notifications", methods=["GET"])
def notifications():
    return mkt.get_notifications()

@app.route("/notifications/read", methods=["POST"])
def notifications_read():
    return mkt.mark_notifications_read()

@app.route("/marketplace_stats", methods=["GET"])
def marketplace_stats():
    return mkt.marketplace_stats()


# ==========================================
# AI USED-CAR PRICE ESTIMATOR
# ==========================================

@app.route("/estimate_price", methods=["POST"])
def estimate_price():
    return pp.estimate_price()

@app.route("/price_model_metrics", methods=["GET"])
def price_model_metrics():
    return pp.price_metrics()


# ==========================================
# STATIC: LISTING IMAGES
# ==========================================

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    safe = os.path.basename(filename)
    return send_from_directory("uploads", safe)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
