"""Vehicle & showroom routes.

Covers the showroom CRUD entities (cars, customers, employees, bookings,
payments), aggregate read queries, and the peer-to-peer marketplace
endpoints (listings, images, enquiries, notifications).
"""

from flask import Blueprint

from backend.services import car_service as svc
from backend.services import marketplace_service as mkt

car_bp = Blueprint("cars", __name__)


# =========================================================
# SHOWROOM READS / METRICS
# =========================================================

@car_bp.route("/get_user_cars", methods=["GET"])
def get_user_cars():
    return svc.get_user_car()


@car_bp.route("/get_showroom_metrics", methods=["GET"])
def get_showroom_metrics():
    return svc.showroom_metrics()


@car_bp.route("/select")
def select_data():
    return svc.select_data()


@car_bp.route("/total_vehicles")
def total_vehicles():
    return svc.total_vehicles()


# =========================================================
# CARS CRUD
# =========================================================

@car_bp.route("/add_car", methods=["POST"])
def add_car():
    return svc.insert_cars()


@car_bp.route("/get_cars", methods=["GET"])
def get_cars():
    return svc.cars()


@car_bp.route("/update_car", methods=["POST", "PUT"])
def update_car():
    return svc.update_cars()


@car_bp.route("/delete_car", methods=["POST", "DELETE"])
def delete_car():
    return svc.delete_cars()


# =========================================================
# CUSTOMER CRUD
# =========================================================

@car_bp.route("/add_customer", methods=["POST"])
def add_customer():
    return svc.insert_customer()


@car_bp.route("/get_customers", methods=["GET"])
def get_customers():
    return svc.customers()


@car_bp.route("/update_customer", methods=["POST", "PUT"])
def update_customer():
    return svc.update_customer()


@car_bp.route("/delete_customer", methods=["POST", "DELETE"])
def delete_customer():
    return svc.delete_customer()


# =========================================================
# EMPLOYEES CRUD
# =========================================================

@car_bp.route("/add_employee", methods=["POST"])
def add_employee():
    return svc.insert_employee()


@car_bp.route("/get_employees", methods=["GET"])
def get_employees():
    return svc.employees()


@car_bp.route("/update_employee", methods=["POST", "PUT"])
def update_employee():
    return svc.update_employee()


@car_bp.route("/delete_employee", methods=["POST", "DELETE"])
def delete_employee():
    return svc.delete_employee()


# =========================================================
# BOOKING CRUD
# =========================================================

@car_bp.route("/add_booking", methods=["POST"])
def add_booking():
    return svc.insert_booking()


@car_bp.route("/get_bookings", methods=["GET"])
def get_bookings():
    return svc.bookings()


@car_bp.route("/update_booking", methods=["POST", "PUT"])
def update_booking():
    return svc.update_booking()


@car_bp.route("/delete_booking", methods=["POST", "DELETE"])
def delete_booking():
    return svc.delete_booking()


# =========================================================
# PAYMENT CRUD
# =========================================================

@car_bp.route("/add_payment", methods=["POST"])
def add_payment():
    return svc.insert_payment()


@car_bp.route("/get_payments", methods=["GET"])
def get_payments():
    return svc.payments()


@car_bp.route("/update_payment", methods=["POST", "PUT"])
def update_payment():
    return svc.update_payment()


@car_bp.route("/delete_payment", methods=["POST", "DELETE"])
def delete_payment():
    return svc.delete_payment()


# =========================================================
# MARKETPLACE: LISTINGS
# =========================================================

@car_bp.route("/listings", methods=["GET"])
def listings():
    return mkt.get_listings()


@car_bp.route("/my_listings", methods=["GET"])
def my_listings():
    return mkt.get_my_listings()


@car_bp.route("/listing_detail", methods=["GET"])
def listing_detail():
    return mkt.get_listing_detail()


@car_bp.route("/create_listing", methods=["POST"])
def create_listing():
    return mkt.create_listing()


@car_bp.route("/update_listing", methods=["POST", "PUT"])
def update_listing():
    return mkt.update_listing()


@car_bp.route("/delete_listing", methods=["POST", "DELETE"])
def delete_listing():
    return mkt.delete_listing()


@car_bp.route("/set_listing_status", methods=["POST"])
def set_listing_status():
    return mkt.set_listing_status()


@car_bp.route("/admin_moderate_listing", methods=["POST"])
def admin_moderate_listing():
    return mkt.admin_moderate_listing()


@car_bp.route("/listings/<int:listing_id>/images", methods=["POST"])
def upload_listing_images(listing_id):
    # listing_id also accepted via query param fallback inside handler
    return mkt.upload_listing_images()


# =========================================================
# MARKETPLACE: ENQUIRIES & NOTIFICATIONS
# =========================================================

@car_bp.route("/enquiries", methods=["GET"])
def enquiries():
    return mkt.get_enquiries()


@car_bp.route("/create_enquiry", methods=["POST"])
def create_enquiry():
    return mkt.create_enquiry()


@car_bp.route("/update_enquiry_status", methods=["POST"])
def update_enquiry_status():
    return mkt.update_enquiry_status()


@car_bp.route("/notifications", methods=["GET"])
def notifications():
    return mkt.get_notifications()


@car_bp.route("/notifications/read", methods=["POST"])
def notifications_read():
    return mkt.mark_notifications_read()


@car_bp.route("/marketplace_stats", methods=["GET"])
def marketplace_stats():
    return mkt.marketplace_stats()
