"""
Marketplace backend handlers for AutoDrive.

Covers user-to-user vehicle listings, listing images, buyer enquiries and
in-app notifications. All queries are parameterized and ownership is verified
server-side before any mutation.
"""

import os
import sqlite3
import uuid
from datetime import datetime, timezone

from flask import jsonify, request
from werkzeug.utils import secure_filename

from backend.config import settings
from database.db_connection import connect

UPLOAD_FOLDER = str(settings.UPLOAD_FOLDER)
ALLOWED_EXTENSIONS = settings.ALLOWED_EXTENSIONS
MAX_IMAGE_BYTES = settings.MAX_IMAGE_BYTES
MAX_IMAGES_PER_LISTING = settings.MAX_IMAGES_PER_LISTING

LISTING_STATUSES = {"Pending Approval", "Active", "Paused", "Sold", "Rejected"}
ENQUIRY_STATUSES = {"New", "Contacted", "Negotiating", "Accepted", "Rejected"}


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _user_role(user_id):
    conn, cmd = connect()
    cmd.execute("SELECT role FROM users WHERE id = ?", (user_id,))
    row = cmd.fetchone()
    conn.close()
    return row[0] if row else None


def _is_admin(user_id):
    return (_user_role(user_id) or "").lower() == "admin"


def _listing_owner(listing_id):
    conn, cmd = connect()
    cmd.execute("SELECT Seller_ID FROM vehicle_listings WHERE Listing_ID = ?", (listing_id,))
    row = cmd.fetchone()
    conn.close()
    return row[0] if row else None


def _notify(user_id, message, ntype="info"):
    conn, cmd = connect()
    cmd.execute(
        "INSERT INTO notifications (User_ID, Message, Notification_Type, Is_Read, Created_At) VALUES (?, ?, ?, 0, ?)",
        (user_id, message, ntype, _now()),
    )
    conn.commit()
    conn.close()


def _allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# =========================================================
# LISTINGS
# =========================================================

def create_listing():
    data = request.get_json(silent=True) or {}
    seller_id = data.get("seller_id")
    if not seller_id:
        return jsonify({"success": False, "message": "seller_id is required"}), 400
    if _user_role(seller_id) != "user":
        return jsonify({"success": False, "message": "Only registered users can create listings"}), 403

    required = ["brand", "model", "year", "expected_price"]
    for field in required:
        if data.get(field) in (None, ""):
            return jsonify({"success": False, "message": f"Missing required field: {field}"}), 400

    try:
        year = int(data["year"])
        price = float(data["expected_price"])
        km = int(data.get("kilometres_driven") or 0)
        owners = int(data.get("owners") or 1)
        engine_cc = int(data["engine_cc"]) if data.get("engine_cc") else None
        original_price = float(data["original_price"]) if data.get("original_price") else None
    except (TypeError, ValueError):
        return jsonify({"success": False, "message": "Invalid numeric value"}), 400

    if year < 1980 or year > datetime.now().year + 1:
        return jsonify({"success": False, "message": "Invalid manufacturing year"}), 400
    if price <= 0:
        return jsonify({"success": False, "message": "Expected price must be greater than zero"}), 400

    now = _now()
    conn, cmd = connect()
    try:
        cmd.execute("""
            INSERT INTO vehicle_listings (
                Seller_ID, Brand, Model, Variant, Year, Expected_Price, Original_Price,
                Kilometres_Driven, Fuel_Type, Transmission, Engine_CC, Owners,
                Registration_Location, Condition, Exterior_Condition, Interior_Condition,
                Scratches, Dents, Tyre_Condition, Engine_Condition,
                Accident_History, Service_History, Description, Contact_Phone,
                Status, Created_At, Updated_At
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            seller_id,
            str(data["brand"]).strip(),
            str(data["model"]).strip(),
            data.get("variant"),
            year,
            price,
            original_price,
            km,
            data.get("fuel_type"),
            data.get("transmission"),
            engine_cc,
            owners,
            data.get("registration_location"),
            data.get("condition"),
            data.get("exterior_condition"),
            data.get("interior_condition"),
            data.get("scratches"),
            data.get("dents"),
            data.get("tyre_condition"),
            data.get("engine_condition"),
            data.get("accident_history"),
            data.get("service_history"),
            data.get("description"),
            data.get("contact_phone"),
            "Active",
            now,
            now,
        ))
        listing_id = cmd.lastrowid
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        conn.close()
        return jsonify({"success": False, "message": f"Database error: {e}"}), 500
    conn.close()

    return jsonify({"success": True, "message": "Vehicle listing published", "listing_id": listing_id})


def update_listing():
    data = request.get_json(silent=True) or {}
    listing_id = data.get("listing_id")
    user_id = data.get("user_id")
    if not listing_id or not user_id:
        return jsonify({"success": False, "message": "listing_id and user_id are required"}), 400

    owner = _listing_owner(listing_id)
    if owner is None:
        return jsonify({"success": False, "message": "Listing not found"}), 404
    if owner != user_id and not _is_admin(user_id):
        return jsonify({"success": False, "message": "You can only edit your own listings"}), 403

    editable = [
        "Brand", "Model", "Variant", "Year", "Expected_Price", "Original_Price",
        "Kilometres_Driven", "Fuel_Type", "Transmission", "Engine_CC", "Owners",
        "Registration_Location", "Condition", "Exterior_Condition", "Interior_Condition",
        "Scratches", "Dents", "Tyre_Condition", "Engine_Condition",
        "Accident_History", "Service_History", "Description", "Contact_Phone",
    ]
    key_map = {
        "brand": "Brand", "model": "Model", "variant": "Variant", "year": "Year",
        "expected_price": "Expected_Price", "original_price": "Original_Price",
        "kilometres_driven": "Kilometres_Driven", "fuel_type": "Fuel_Type",
        "transmission": "Transmission", "engine_cc": "Engine_CC", "owners": "Owners",
        "registration_location": "Registration_Location", "condition": "Condition",
        "exterior_condition": "Exterior_Condition", "interior_condition": "Interior_Condition",
        "scratches": "Scratches", "dents": "Dents", "tyre_condition": "Tyre_Condition",
        "engine_condition": "Engine_Condition", "accident_history": "Accident_History",
        "service_history": "Service_History", "description": "Description",
        "contact_phone": "Contact_Phone",
    }

    sets, params = [], []
    for key, col in key_map.items():
        if key in data and data[key] is not None:
            sets.append(f"{col} = ?")
            params.append(data[key])
    if not sets:
        return jsonify({"success": False, "message": "No fields to update"}), 400

    sets.append("Updated_At = ?")
    params.append(_now())
    params.append(listing_id)

    conn, cmd = connect()
    cmd.execute(f"UPDATE vehicle_listings SET {', '.join(sets)} WHERE Listing_ID = ?", params)
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": "Listing updated"})


def delete_listing():
    data = request.get_json(silent=True) or {}
    listing_id = data.get("listing_id")
    user_id = data.get("user_id")
    if not listing_id or not user_id:
        return jsonify({"success": False, "message": "listing_id and user_id are required"}), 400

    owner = _listing_owner(listing_id)
    if owner is None:
        return jsonify({"success": False, "message": "Listing not found"}), 404
    if owner != user_id and not _is_admin(user_id):
        return jsonify({"success": False, "message": "You can only delete your own listings"}), 403

    conn, cmd = connect()
    cmd.execute("DELETE FROM vehicle_listings WHERE Listing_ID = ?", (listing_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": "Listing deleted"})


def set_listing_status():
    data = request.get_json(silent=True) or {}
    listing_id = data.get("listing_id")
    user_id = data.get("user_id")
    status = data.get("status")
    if not listing_id or not user_id or not status:
        return jsonify({"success": False, "message": "listing_id, user_id and status are required"}), 400
    if status not in LISTING_STATUSES:
        return jsonify({"success": False, "message": f"Invalid status. Allowed: {sorted(LISTING_STATUSES)}"}), 400

    owner = _listing_owner(listing_id)
    if owner is None:
        return jsonify({"success": False, "message": "Listing not found"}), 404
    if owner != user_id and not _is_admin(user_id):
        return jsonify({"success": False, "message": "You can only change your own listings"}), 403

    conn, cmd = connect()
    cmd.execute(
        "UPDATE vehicle_listings SET Status = ?, Updated_At = ? WHERE Listing_ID = ?",
        (status, _now(), listing_id),
    )
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": f"Listing marked as {status}"})


def admin_moderate_listing():
    """Admin-only approval / rejection of listings."""
    data = request.get_json(silent=True) or {}
    listing_id = data.get("listing_id")
    admin_id = data.get("admin_id")
    status = data.get("status")
    if not listing_id or not admin_id or not status:
        return jsonify({"success": False, "message": "listing_id, admin_id and status are required"}), 400
    if not _is_admin(admin_id):
        return jsonify({"success": False, "message": "Admin access required"}), 403
    if status not in {"Active", "Rejected", "Pending Approval"}:
        return jsonify({"success": False, "message": "Admin can set Active, Rejected or Pending Approval"}), 400

    conn, cmd = connect()
    cmd.execute("SELECT Seller_ID FROM vehicle_listings WHERE Listing_ID = ?", (listing_id,))
    row = cmd.fetchone()
    if not row:
        conn.close()
        return jsonify({"success": False, "message": "Listing not found"}), 404
    cmd.execute(
        "UPDATE vehicle_listings SET Status = ?, Updated_At = ? WHERE Listing_ID = ?",
        (status, _now(), listing_id),
    )
    seller_id = row[0]
    conn.commit()
    conn.close()

    if status == "Active":
        _notify(seller_id, "Your vehicle listing has been approved and is now live in the marketplace.", "listing")
    elif status == "Rejected":
        _notify(seller_id, "Your vehicle listing was rejected by moderation. Please review and update it.", "listing")
    return jsonify({"success": True, "message": f"Listing set to {status}"})


def _listing_row_to_dict(row, cols):
    d = dict(zip(cols, row))
    d["price_formatted"] = f"₹{d.get('Expected_Price') or 0:,.0f}"
    return d


_LISTING_COLS = [
    "Listing_ID", "Seller_ID", "Brand", "Model", "Variant", "Year", "Expected_Price",
    "Original_Price", "Kilometres_Driven", "Fuel_Type", "Transmission", "Engine_CC",
    "Owners", "Registration_Location", "Condition", "Exterior_Condition",
    "Interior_Condition", "Scratches", "Dents", "Tyre_Condition", "Engine_Condition",
    "Accident_History", "Service_History", "Description", "Contact_Phone",
    "Status", "Created_At", "Updated_At",
]


def get_listings():
    """Public marketplace browse. Only Active listings are shown by default."""
    status_filter = request.args.get("status", "Active")
    brand = request.args.get("brand")
    fuel = request.args.get("fuel_type")
    transmission = request.args.get("transmission")
    location = request.args.get("location")
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    min_year = request.args.get("min_year", type=int)
    max_year = request.args.get("max_year", type=int)
    max_km = request.args.get("max_km", type=int)
    condition = request.args.get("condition")
    sort = request.args.get("sort", "newest")

    where, params = [], []
    if status_filter != "all":
        where.append("vl.Status = ?")
        params.append(status_filter)
    if brand and brand != "All":
        where.append("vl.Brand = ?")
        params.append(brand)
    if fuel and fuel != "All":
        where.append("vl.Fuel_Type = ?")
        params.append(fuel)
    if transmission and transmission != "All":
        where.append("vl.Transmission = ?")
        params.append(transmission)
    if location and location != "All":
        where.append("vl.Registration_Location = ?")
        params.append(location)
    if condition and condition != "All":
        where.append("vl.Condition = ?")
        params.append(condition)
    if min_price is not None:
        where.append("vl.Expected_Price >= ?")
        params.append(min_price)
    if max_price is not None:
        where.append("vl.Expected_Price <= ?")
        params.append(max_price)
    if min_year is not None:
        where.append("vl.Year >= ?")
        params.append(min_year)
    if max_year is not None:
        where.append("vl.Year <= ?")
        params.append(max_year)
    if max_km is not None:
        where.append("vl.Kilometres_Driven <= ?")
        params.append(max_km)

    order = {
        "newest": "vl.Created_At DESC",
        "price_low": "vl.Expected_Price ASC",
        "price_high": "vl.Expected_Price DESC",
        "year_new": "vl.Year DESC",
    }.get(sort, "vl.Created_At DESC")

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    query = f"""
        SELECT vl.*, u.username AS Seller_Name,
               (SELECT COUNT(*) FROM buyer_enquiries be WHERE be.Listing_ID = vl.Listing_ID) AS Enquiry_Count,
               (SELECT li.Image_Path FROM listing_images li WHERE li.Listing_ID = vl.Listing_ID
                ORDER BY li.Image_ID LIMIT 1) AS Cover_Image
        FROM vehicle_listings vl
        LEFT JOIN users u ON vl.Seller_ID = u.id
        {where_sql}
        ORDER BY {order}
    """

    conn, cmd = connect()
    cmd.execute(query, params)
    rows = cmd.fetchall()
    cols = [d[0] for d in cmd.description]
    conn.close()

    listings = []
    for row in rows:
        d = _listing_row_to_dict(row, cols)
        listings.append(d)
    return jsonify(listings)


def get_my_listings():
    seller_id = request.args.get("seller_id", type=int)
    if not seller_id:
        return jsonify({"success": False, "message": "seller_id is required"}), 400
    conn, cmd = connect()
    cmd.execute("""
        SELECT vl.*, u.username AS Seller_Name,
               (SELECT COUNT(*) FROM buyer_enquiries be WHERE be.Listing_ID = vl.Listing_ID) AS Enquiry_Count,
               (SELECT li.Image_Path FROM listing_images li WHERE li.Listing_ID = vl.Listing_ID
                ORDER BY li.Image_ID LIMIT 1) AS Cover_Image
        FROM vehicle_listings vl
        LEFT JOIN users u ON vl.Seller_ID = u.id
        WHERE vl.Seller_ID = ?
        ORDER BY vl.Created_At DESC
    """, (seller_id,))
    rows = cmd.fetchall()
    cols = [d[0] for d in cmd.description]
    conn.close()
    return jsonify([_listing_row_to_dict(r, cols) for r in rows])


def get_listing_detail():
    listing_id = request.args.get("listing_id", type=int)
    if not listing_id:
        return jsonify({"success": False, "message": "listing_id is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        SELECT vl.*, u.username AS Seller_Name
        FROM vehicle_listings vl
        LEFT JOIN users u ON vl.Seller_ID = u.id
        WHERE vl.Listing_ID = ?
    """, (listing_id,))
    row = cmd.fetchone()
    cols = [d[0] for d in cmd.description]
    if not row:
        conn.close()
        return jsonify({"success": False, "message": "Listing not found"}), 404
    listing = _listing_row_to_dict(row, cols)

    cmd.execute(
        "SELECT Image_ID, Image_Path, Uploaded_At FROM listing_images WHERE Listing_ID = ? ORDER BY Image_ID",
        (listing_id,),
    )
    images = [dict(zip(["Image_ID", "Image_Path", "Uploaded_At"], r)) for r in cmd.fetchall()]

    cmd.execute("""
        SELECT be.Enquiry_ID, be.Message, be.Status, be.Created_At, u.username AS Buyer_Name
        FROM buyer_enquiries be
        LEFT JOIN users u ON be.Buyer_ID = u.id
        WHERE be.Listing_ID = ?
    """, (listing_id,))
    enquiries = [dict(zip(["Enquiry_ID", "Message", "Status", "Created_At", "Buyer_Name"], r)) for r in cmd.fetchall()]
    conn.close()

    listing["images"] = images
    listing["enquiries"] = enquiries
    return jsonify(listing)


# =========================================================
# IMAGES
# =========================================================

def upload_listing_images():
    listing_id = (request.view_args or {}).get("listing_id") or request.args.get("listing_id", type=int)
    user_id = request.args.get("user_id", type=int) or (request.form.get("user_id", type=int) if request.form else None)
    if not listing_id or not user_id:
        return jsonify({"success": False, "message": "listing_id and user_id are required"}), 400

    owner = _listing_owner(listing_id)
    if owner is None:
        return jsonify({"success": False, "message": "Listing not found"}), 404
    if owner != user_id and not _is_admin(user_id):
        return jsonify({"success": False, "message": "You can only upload images to your own listings"}), 403

    files = request.files.getlist("images")
    if not files:
        return jsonify({"success": False, "message": "No files uploaded"}), 400

    conn, cmd = connect()
    cmd.execute("SELECT COUNT(*) FROM listing_images WHERE Listing_ID = ?", (listing_id,))
    existing = cmd.fetchone()[0]
    conn.close()

    if existing + len(files) > MAX_IMAGES_PER_LISTING:
        return jsonify({"success": False, "message": f"Maximum {MAX_IMAGES_PER_LISTING} images per listing"}), 400

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    saved = []
    for f in files:
        if not f or not f.filename:
            continue
        if not _allowed_file(f.filename):
            return jsonify({"success": False, "message": f"File type not allowed: {f.filename}"}), 400
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(0)
        if size > MAX_IMAGE_BYTES:
            return jsonify({"success": False, "message": f"File too large (max 5MB): {f.filename}"}), 400

        ext = secure_filename(f.filename).rsplit(".", 1)[1].lower()
        filename = f"listing_{listing_id}_{uuid.uuid4().hex[:12]}.{ext}"
        path = os.path.join(UPLOAD_FOLDER, filename)
        f.save(path)

        conn, cmd = connect()
        cmd.execute(
            "INSERT INTO listing_images (Listing_ID, Image_Path, Uploaded_At) VALUES (?, ?, ?)",
            (listing_id, f"/uploads/{filename}", _now()),
        )
        conn.commit()
        conn.close()
        saved.append(f"/uploads/{filename}")

    if not saved:
        return jsonify({"success": False, "message": "No valid images uploaded"}), 400
    return jsonify({"success": True, "message": f"{len(saved)} image(s) uploaded", "images": saved})


# =========================================================
# ENQUIRIES
# =========================================================

def create_enquiry():
    data = request.get_json(silent=True) or {}
    listing_id = data.get("listing_id")
    buyer_id = data.get("buyer_id")
    message = (data.get("message") or "").strip()

    if not listing_id or not buyer_id:
        return jsonify({"success": False, "message": "listing_id and buyer_id are required"}), 400
    if _user_role(buyer_id) != "user":
        return jsonify({"success": False, "message": "Only registered users can send enquiries"}), 403

    conn, cmd = connect()
    cmd.execute("""
        SELECT vl.Seller_ID, vl.Status, vl.Brand, vl.Model, vl.Listing_ID
        FROM vehicle_listings vl WHERE vl.Listing_ID = ?
    """, (listing_id,))
    row = cmd.fetchone()
    if not row:
        conn.close()
        return jsonify({"success": False, "message": "Listing not found"}), 404

    seller_id, status, brand, model, _ = row
    if seller_id == buyer_id:
        conn.close()
        return jsonify({"success": False, "message": "You cannot enquire about your own listing"}), 400
    if status != "Active":
        conn.close()
        return jsonify({"success": False, "message": "This listing is not currently active"}), 400

    cmd.execute(
        "SELECT Enquiry_ID FROM buyer_enquiries WHERE Listing_ID = ? AND Buyer_ID = ?",
        (listing_id, buyer_id),
    )
    if cmd.fetchone():
        conn.close()
        return jsonify({"success": False, "message": "You have already sent an enquiry for this vehicle"}), 409

    try:
        cmd.execute("""
            INSERT INTO buyer_enquiries (Listing_ID, Buyer_ID, Seller_ID, Message, Status, Created_At, Updated_At)
            VALUES (?, ?, ?, ?, 'New', ?, ?)
        """, (listing_id, buyer_id, seller_id, message, _now(), _now()))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"success": False, "message": "You have already sent an enquiry for this vehicle"}), 409
    conn.close()

    buyer_name = "A buyer"
    conn, cmd = connect()
    cmd.execute("SELECT username FROM users WHERE id = ?", (buyer_id,))
    u = cmd.fetchone()
    if u:
        buyer_name = u[0]
    conn.close()
    _notify(
        seller_id,
        f"{buyer_name} is interested in your {brand} {model} listing.",
        "enquiry",
    )
    return jsonify({"success": True, "message": "Enquiry sent successfully"})


def get_enquiries():
    """Seller view: enquiries for listings owned by seller_id."""
    seller_id = request.args.get("seller_id", type=int)
    if not seller_id:
        return jsonify({"success": False, "message": "seller_id is required"}), 400

    conn, cmd = connect()
    cmd.execute("""
        SELECT be.Enquiry_ID, be.Listing_ID, be.Buyer_ID, be.Seller_ID, be.Message,
               be.Status, be.Created_At, be.Updated_At,
               u.username AS Buyer_Name, u.email AS Buyer_Email,
               vl.Brand, vl.Model, vl.Year, vl.Expected_Price, vl.Status AS Listing_Status
        FROM buyer_enquiries be
        LEFT JOIN users u ON be.Buyer_ID = u.id
        LEFT JOIN vehicle_listings vl ON be.Listing_ID = vl.Listing_ID
        WHERE be.Seller_ID = ?
        ORDER BY be.Created_At DESC
    """, (seller_id,))
    rows = cmd.fetchall()
    cols = [d[0] for d in cmd.description]
    conn.close()
    return jsonify([dict(zip(cols, r)) for r in rows])


def update_enquiry_status():
    data = request.get_json(silent=True) or {}
    enquiry_id = data.get("enquiry_id")
    user_id = data.get("user_id")
    status = data.get("status")
    if not enquiry_id or not user_id or not status:
        return jsonify({"success": False, "message": "enquiry_id, user_id and status are required"}), 400
    if status not in ENQUIRY_STATUSES:
        return jsonify({"success": False, "message": f"Invalid status. Allowed: {sorted(ENQUIRY_STATUSES)}"}), 400

    conn, cmd = connect()
    cmd.execute("SELECT Seller_ID, Buyer_ID FROM buyer_enquiries WHERE Enquiry_ID = ?", (enquiry_id,))
    row = cmd.fetchone()
    if not row:
        conn.close()
        return jsonify({"success": False, "message": "Enquiry not found"}), 404
    seller_id, buyer_id = row
    if seller_id != user_id and not _is_admin(user_id):
        conn.close()
        return jsonify({"success": False, "message": "Only the seller can update enquiry status"}), 403

    cmd.execute(
        "UPDATE buyer_enquiries SET Status = ?, Updated_At = ? WHERE Enquiry_ID = ?",
        (status, _now(), enquiry_id),
    )
    conn.commit()
    conn.close()
    _notify(buyer_id, f"The seller updated your enquiry status to '{status}'.", "enquiry")
    return jsonify({"success": True, "message": f"Enquiry marked as {status}"})


# =========================================================
# NOTIFICATIONS
# =========================================================

def get_notifications():
    user_id = request.args.get("user_id", type=int)
    if not user_id:
        return jsonify({"success": False, "message": "user_id is required"}), 400
    conn, cmd = connect()
    cmd.execute("""
        SELECT Notification_ID, Message, Notification_Type, Is_Read, Created_At
        FROM notifications WHERE User_ID = ? ORDER BY Created_At DESC LIMIT 100
    """, (user_id,))
    rows = cmd.fetchall()
    cols = [d[0] for d in cmd.description]
    unread = sum(1 for r in rows if not r[3])
    conn.close()
    return jsonify({"notifications": [dict(zip(cols, r)) for r in rows], "unread": unread})


def mark_notifications_read():
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"success": False, "message": "user_id is required"}), 400
    conn, cmd = connect()
    cmd.execute("UPDATE notifications SET Is_Read = 1 WHERE User_ID = ?", (user_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})


# =========================================================
# ANALYTICS
# =========================================================

def marketplace_stats():
    conn, cmd = connect()
    stats = {}

    cmd.execute("SELECT COUNT(*) FROM vehicle_listings")
    stats["total_listings"] = cmd.fetchone()[0]
    cmd.execute("SELECT COUNT(*) FROM vehicle_listings WHERE Status = 'Active'")
    stats["active_listings"] = cmd.fetchone()[0]
    cmd.execute("SELECT COUNT(*) FROM vehicle_listings WHERE Status = 'Sold'")
    stats["sold_listings"] = cmd.fetchone()[0]
    cmd.execute("SELECT COUNT(*) FROM vehicle_listings WHERE Status IN ('Paused','Pending Approval')")
    stats["paused_listings"] = cmd.fetchone()[0]
    cmd.execute("SELECT COALESCE(AVG(Expected_Price),0) FROM vehicle_listings WHERE Status = 'Active'")
    stats["avg_asking_price"] = round(cmd.fetchone()[0], 2)
    cmd.execute("SELECT COALESCE(AVG(Kilometres_Driven),0) FROM vehicle_listings WHERE Status = 'Active'")
    stats["avg_kilometres"] = round(cmd.fetchone()[0], 0)
    cmd.execute("SELECT COUNT(*) FROM buyer_enquiries")
    stats["total_enquiries"] = cmd.fetchone()[0]

    cmd.execute("""
        SELECT Brand, COUNT(*) AS cnt FROM vehicle_listings
        WHERE Status = 'Active' GROUP BY Brand ORDER BY cnt DESC LIMIT 10
    """)
    stats["top_brands"] = [{"brand": r[0], "count": r[1]} for r in cmd.fetchall()]

    cmd.execute("""
        SELECT Registration_Location, COUNT(*) AS cnt FROM vehicle_listings
        WHERE Status = 'Active' AND Registration_Location IS NOT NULL AND Registration_Location != ''
        GROUP BY Registration_Location ORDER BY cnt DESC LIMIT 10
    """)
    stats["top_locations"] = [{"location": r[0], "count": r[1]} for r in cmd.fetchall()]

    cmd.execute("""
        SELECT Condition, COUNT(*) AS cnt FROM vehicle_listings
        WHERE Status = 'Active' AND Condition IS NOT NULL AND Condition != ''
        GROUP BY Condition
    """)
    stats["condition_distribution"] = [{"condition": r[0], "count": r[1]} for r in cmd.fetchall()]

    cmd.execute("""
        SELECT Status, COUNT(*) AS cnt FROM vehicle_listings GROUP BY Status
    """)
    stats["status_distribution"] = [{"status": r[0], "count": r[1]} for r in cmd.fetchall()]

    conn.close()
    return jsonify(stats)
