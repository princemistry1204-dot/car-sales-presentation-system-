"""
AutoDrive Marketplace UI - Streamlit pages for:
- AI used-car price estimator
- Sell Your Car (listing creation / management)
- Interested Buyers (enquiry management)
- Buyer Marketplace (browse + enquire)
- Notifications
- Admin marketplace moderation & analytics
"""

import requests
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from frontend.components import page_layout as pl
from utils.helpers import API_BASE_URL

API = API_BASE_URL

CONDITIONS = ["Excellent", "Good", "Fair", "Poor"]
SCRATCHES = ["None", "Minor", "Moderate", "Severe"]
DENTS = ["None", "Minor", "Moderate", "Severe"]
LEVELS4 = ["Excellent", "Good", "Fair", "Poor"]
LEVELS3 = ["Good", "Fair", "Poor"]
FUELS = ["Petrol", "Diesel", "Electric", "Hybrid", "CNG", "LPG"]
TRANS = ["Automatic", "Manual"]
SERVICES = ["Full Service History", "Partial Service History", "No Service History"]
YESNO = ["No", "Yes"]
ENQUIRY_STATUSES = ["New", "Contacted", "Negotiating", "Accepted", "Rejected"]
LISTING_ACTION_STATUSES = ["Active", "Paused", "Sold"]


def _user():
    return st.session_state.get("user", {})


def _user_id():
    u = _user()
    return u.get("id") if isinstance(u, dict) else None


def _username():
    u = _user()
    if not isinstance(u, dict):
        return "User"
    return u.get("name") or u.get("username", "User")


def _api_get(path, **params):
    try:
        r = requests.get(f"{API}{path}", params=params, timeout=15)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def _api_post(path, payload=None, files=None, params=None):
    try:
        if files:
            r = requests.post(f"{API}{path}", data=payload or {}, files=files, params=params, timeout=30)
        else:
            r = requests.post(f"{API}{path}", json=payload or {}, timeout=15)
        try:
            return r.status_code, r.json()
        except Exception:
            return r.status_code, {"success": False, "message": r.text[:200]}
    except Exception as e:
        return 0, {"success": False, "message": f"Backend unreachable: {e}"}


def _inr(v):
    try:
        return f"₹{float(v):,.0f}"
    except Exception:
        return "₹0"


def _img_url(path):
    if not path:
        return None
    if path.startswith("http"):
        return path
    return f"{API}{path}"


# =========================================================
# 1. AI USED-CAR PRICE ESTIMATOR
# =========================================================
def price_estimator_page():
    pl.lovable_header(
        "AI Price Estimator",
        "Estimate the resale value of your used vehicle using our trained ML model",
        badge_text="ML Valuation",
    )

    try:
        metrics = _api_get("/price_model_metrics") or {}
        r2 = metrics.get("r2")
        badge = f"Model R² {r2:.2f}" if r2 is not None else "Model ready"
    except Exception:
        badge = "Model ready"

    with st.form("valuation_form"):
        st.markdown("**Basic Information**")
        c1, c2, c3 = st.columns(3)
        with c1:
            brand = st.text_input("Brand", placeholder="e.g. BMW, Toyota, Hyundai")
            variant = st.text_input("Variant", placeholder="e.g. XUV700 SX")
        with c2:
            model_name = st.text_input("Model", placeholder="e.g. 3 Series, Creta")
            year = st.number_input("Manufacturing Year", min_value=1990, max_value=2030,
                                   value=datetime_year(), step=1)
        with c3:
            fuel = st.selectbox("Fuel Type", FUELS)
            transmission = st.selectbox("Transmission", TRANS)
            engine_cc = st.number_input("Engine Capacity (cc)", min_value=0, value=1500, step=100)

        st.markdown("**Vehicle Usage**")
        c4, c5, c6 = st.columns(3)
        with c4:
            km = st.number_input("Kilometres Driven", min_value=0, value=40000, step=1000)
            owners = st.number_input("Previous Owners", min_value=1, max_value=10, value=1, step=1)
        with c5:
            location = st.text_input("Registration Location", placeholder="e.g. Mumbai")
            original_price = st.number_input("Original Purchase Price (₹, optional)",
                                             min_value=0.0, value=0.0, step=50000.0)
        with c6:
            accident = st.selectbox("Accident History", YESNO)
            service = st.selectbox("Service History", SERVICES)

        st.markdown("**Physical Condition**")
        c7, c8, c9 = st.columns(3)
        with c7:
            condition = st.selectbox("Overall Condition", CONDITIONS)
            exterior = st.selectbox("Exterior Condition", LEVELS4)
        with c8:
            interior = st.selectbox("Interior Condition", LEVELS4)
            scratches = st.selectbox("Scratches", SCRATCHES)
        with c9:
            dents = st.selectbox("Dents", DENTS)
            tyres = st.selectbox("Tyre Condition", LEVELS3)
            engine_cond = st.selectbox("Engine Condition", LEVELS3)

        submitted = st.form_submit_button("⚡ Estimate Resale Value", use_container_width=True)

    if submitted:
        if not brand or not model_name:
            st.warning("Please enter at least Brand and Model.")
            return
        payload = {
            "brand": brand.strip(), "model": model_name.strip(), "variant": variant,
            "year": int(year), "fuel_type": fuel, "transmission": transmission,
            "engine_cc": int(engine_cc) if engine_cc else None,
            "kilometres_driven": int(km), "owners": int(owners),
            "registration_location": location, "original_price": float(original_price) or None,
            "accident_history": accident, "service_history": service,
            "condition": condition, "exterior_condition": exterior,
            "interior_condition": interior, "scratches": scratches, "dents": dents,
            "tyre_condition": tyres, "engine_condition": engine_cond,
        }
        with st.spinner("Running ML valuation..."):
            status, res = _api_post("/estimate_price", payload)
        if status == 200 and res.get("success"):
            _render_valuation_result(res, f"{brand} {model_name}")
        else:
            st.error(res.get("message", "Estimation failed. Is the Flask backend running?"))


def datetime_year():
    import datetime
    return datetime.date.today().year


def _render_valuation_result(res, title):
    est = res.get("estimated_price", 0)
    mn = res.get("min_price", 0)
    mx = res.get("max_price", 0)

    st.markdown(f"### Valuation: {title}")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        pl.lovable_stat_card("Estimated Resale Price", _inr(est), delta=res.get("model_name", "ML Model"), icon="💰")
    with c2:
        pl.lovable_stat_card("Expected Range", f"{_inr(mn)} – {_inr(mx)}", delta="~80% interval", icon="📊")
    with c3:
        dep = res.get("depreciation_pct")
        pl.lovable_stat_card("Depreciation", f"{dep}%" if dep is not None else "N/A",
                             delta=f"Vehicle age: {res.get('vehicle_age')} yrs", icon="📉")
    with c4:
        conf = str(res.get("confidence", "")).title()
        pl.lovable_stat_card("Confidence", conf, delta=f"R² {res.get('model_r2') or 'n/a'}", icon="🎯")

    st.write("")
    left, right = st.columns([3, 2])
    with left:
        st.markdown("**Why this valuation?**")
        for f in res.get("key_factors", []):
            st.markdown(f"- {f}")
        note = res.get("data_note")
        if note:
            st.caption(f"ℹ️ {note}")
    with right:
        similar = res.get("similar_listings") or []
        st.markdown("**Similar marketplace listings**")
        if similar:
            sdf = pd.DataFrame(similar)
            sdf["price_formatted"] = sdf["Expected_Price"].apply(_inr)
            st.dataframe(
                sdf[["Brand", "Model", "Year", "Kilometres_Driven", "price_formatted", "Condition"]]
                .rename(columns={"price_formatted": "Asking Price", "Kilometres_Driven": "KM"}),
                use_container_width=True, hide_index=True,
            )
        else:
            st.caption("No comparable active listings yet — browse the marketplace to compare prices.")


# =========================================================
# 2. SELL YOUR CAR
# =========================================================
def sell_your_car_page():
    user_id = _user_id()
    if not user_id:
        st.warning("Please sign in to list your vehicle.")
        return
    pl.lovable_header("Sell Your Car", "List your personal vehicle on the AutoDrive marketplace",
                      badge_text="Seller Hub")

    # Optional AI estimate recommendation captured from the form state
    if "price_advice" not in st.session_state:
        st.session_state.price_advice = None

    with st.form("sell_car_form"):
        st.markdown("**Vehicle Details**")
        c1, c2, c3 = st.columns(3)
        with c1:
            brand = st.text_input("Brand *", placeholder="e.g. Hyundai")
            variant = st.text_input("Variant", placeholder="e.g. Creta SX")
        with c2:
            model_name = st.text_input("Model *", placeholder="e.g. Creta")
            year = st.number_input("Manufacturing Year *", min_value=1990, max_value=2030,
                                   value=datetime_year() - 3, step=1)
        with c3:
            fuel = st.selectbox("Fuel Type", FUELS)
            transmission = st.selectbox("Transmission", TRANS)
            engine_cc = st.number_input("Engine CC", min_value=0, value=1500, step=100)

        st.markdown("**Pricing & Usage**")
        c4, c5, c6 = st.columns(3)
        with c4:
            expected_price = st.number_input("Expected Selling Price (₹) *", min_value=10000.0,
                                             value=800000.0, step=10000.0)
            original_price = st.number_input("Original Purchase Price (₹, optional)",
                                             min_value=0.0, value=0.0, step=50000.0)
        with c5:
            km = st.number_input("Kilometres Driven", min_value=0, value=40000, step=1000)
            owners = st.number_input("Previous Owners", min_value=1, max_value=10, value=1, step=1)
        with c6:
            location = st.text_input("Registration Location", placeholder="e.g. Pune")
            contact_phone = st.text_input("Contact Phone", placeholder="e.g. +91 98xxxxxx")

        st.markdown("**Condition**")
        c7, c8, c9 = st.columns(3)
        with c7:
            condition = st.selectbox("Overall Condition", CONDITIONS)
            exterior = st.selectbox("Exterior Condition", LEVELS4)
            interior = st.selectbox("Interior Condition", LEVELS4)
        with c8:
            scratches = st.selectbox("Scratches", SCRATCHES)
            dents = st.selectbox("Dents", DENTS)
            tyres = st.selectbox("Tyre Condition", LEVELS3)
        with c9:
            engine_cond = st.selectbox("Engine Condition", LEVELS3)
            accident = st.selectbox("Accident History", YESNO)
            service = st.selectbox("Service History", SERVICES)

        description = st.text_area("Description", height=90,
                                   placeholder="Tell buyers about service, upgrades, reason for selling...")

        st.markdown("**Photos** (upload after publishing, up to 8 images)")
        uploaded = st.file_uploader("Vehicle photos", type=["png", "jpg", "jpeg", "webp"],
                                    accept_multiple_files=True)

        b1, b2 = st.columns(2)
        with b1:
            estimate_clicked = st.form_submit_button("🤖 Get AI Price Estimate", use_container_width=True)
        with b2:
            publish_clicked = st.form_submit_button("📢 Publish Vehicle Listing", use_container_width=True)

    if estimate_clicked:
        if not brand or not model_name:
            st.warning("Enter Brand and Model first.")
        else:
            payload = _listing_payload(brand, model_name, variant, year, fuel, transmission,
                                       engine_cc, expected_price, original_price, km, owners,
                                       location, accident, service, condition, exterior, interior,
                                       scratches, dents, tyres, engine_cond, contact_phone)
            with st.spinner("Estimating market value..."):
                status, res = _api_post("/estimate_price", payload)
            if status == 200 and res.get("success"):
                est = res["estimated_price"]
                mn, mx = res["min_price"], res["max_price"]
                ask = float(expected_price)
                if ask < mn:
                    advice = ("below", f"Your asking price {_inr(ask)} is **below** the estimated market range "
                                      f"({_inr(mn)} – {_inr(mx)}). You may be underselling.")
                elif ask > mx:
                    advice = ("above", f"Your asking price {_inr(ask)} is **above** the estimated market range "
                                       f"({_inr(mn)} – {_inr(mx)}). Consider adjusting to attract buyers.")
                else:
                    advice = ("within", f"Your asking price {_inr(ask)} is **within** the estimated market range "
                                        f"({_inr(mn)} – {_inr(mx)}). Good positioning.")
                st.session_state.price_advice = {**res, "advice": advice, "asking": ask}
            else:
                st.error(res.get("message", "Estimation unavailable"))

    advice = st.session_state.get("price_advice")
    if advice:
        tone, msg = advice["advice"]
        color = {"below": "✅", "within": "💡", "above": "⚠️"}[tone]
        st.info(f"{color} AI Pricing Advice: {msg} *(Estimated: {_inr(advice['estimated_price'])})*")

    if publish_clicked:
        if not brand or not model_name or expected_price <= 0:
            st.warning("Brand, Model and a valid Expected Selling Price are required.")
        else:
            payload = _listing_payload(brand, model_name, variant, year, fuel, transmission,
                                       engine_cc, expected_price, original_price, km, owners,
                                       location, accident, service, condition, exterior, interior,
                                       scratches, dents, tyres, engine_cond, contact_phone)
            payload["seller_id"] = user_id
            payload["description"] = description
            status, res = _api_post("/create_listing", payload)
            if status == 200 and res.get("success"):
                listing_id = res.get("listing_id")
                if uploaded:
                    files = [("images", (f.name, f.getvalue())) for f in uploaded]
                    s2, r2 = _api_post(f"/listings/{listing_id}/images", files=files,
                                       params={"user_id": user_id})
                    if s2 != 200 or not r2.get("success"):
                        st.warning(f"Listing created but image upload failed: {r2.get('message')}")
                st.success("🎉 Vehicle listing published! Find it under 'My Listed Cars'.")
                st.session_state.price_advice = None
                st.rerun()
            else:
                st.error(res.get("message", "Failed to publish listing"))


def _listing_payload(brand, model_name, variant, year, fuel, transmission, engine_cc,
                     expected_price, original_price, km, owners, location, accident, service,
                     condition, exterior, interior, scratches, dents, tyres, engine_cond,
                     contact_phone):
    return {
        "brand": brand.strip(), "model": model_name.strip(), "variant": variant,
        "year": int(year), "fuel_type": fuel, "transmission": transmission,
        "engine_cc": int(engine_cc) if engine_cc else None,
        "expected_price": float(expected_price),
        "original_price": float(original_price) if original_price else None,
        "kilometres_driven": int(km), "owners": int(owners),
        "registration_location": location, "contact_phone": contact_phone,
        "accident_history": accident, "service_history": service,
        "condition": condition, "exterior_condition": exterior, "interior_condition": interior,
        "scratches": scratches, "dents": dents, "tyre_condition": tyres,
        "engine_condition": engine_cond,
    }


# =========================================================
# 3. MY LISTED CARS
# =========================================================
def my_listings_page():
    user_id = _user_id()
    if not user_id:
        st.warning("Please sign in.")
        return
    pl.lovable_header("My Listed Cars", "Manage your marketplace vehicle listings",
                      badge_text="Seller Hub")

    listings = _api_get("/my_listings", seller_id=user_id) or []
    if not listings:
        st.info("You have no listings yet. Head to **Sell Your Car** to publish your first vehicle.")
        return

    df = pd.DataFrame(listings)
    df["Price"] = df["Expected_Price"].apply(_inr)
    df["KM"] = df["Kilometres_Driven"].apply(lambda v: f"{int(v):,}")
    show = df[["Listing_ID", "Brand", "Model", "Year", "Price", "KM", "Status", "Enquiry_Count"]].rename(
        columns={"Listing_ID": "ID", "Enquiry_Count": "Enquiries", "Year": "Year"})
    pl.render_data_table(show, caption="Your Listings", status_col="Status")

    st.write("")
    st.markdown("**Manage a listing**")
    options = {f"#{r['Listing_ID']} — {r['Brand']} {r['Model']} ({r['Year']}) [{r['Status']}]": r
               for _, r in df.iterrows()}
    sel_label = st.selectbox("Select listing", list(options.keys()))
    row = options[sel_label]
    lid = row["Listing_ID"]

    tab_status, tab_edit, tab_images, tab_delete = st.tabs(
        ["Status", "Edit Details", "Photos", "Delete"])

    with tab_status:
        st.write(f"Current status: **{row['Status']}**")
        new_status = st.selectbox("Change status", LISTING_ACTION_STATUSES,
                                  index=LISTING_ACTION_STATUSES.index(row["Status"])
                                  if row["Status"] in LISTING_ACTION_STATUSES else 0)
        if st.button("Update Status", key=f"status_{lid}"):
            s, r = _api_post("/set_listing_status",
                             {"listing_id": lid, "user_id": user_id, "status": new_status})
            if s == 200 and r.get("success"):
                st.success(r["message"]); st.rerun()
            else:
                st.error(r.get("message", "Failed"))
        st.caption("Statuses: Active (visible), Paused (hidden), Sold (marked as sold).")

    with tab_edit:
        with st.form(f"edit_listing_{lid}"):
            c1, c2 = st.columns(2)
            with c1:
                e_brand = st.text_input("Brand", value=row["Brand"])
                e_model = st.text_input("Model", value=row["Model"])
                e_year = st.number_input("Year", min_value=1990, max_value=2030, value=int(row["Year"]))
                e_fuel = st.selectbox("Fuel", FUELS, index=FUELS.index(row["Fuel_Type"]) if row["Fuel_Type"] in FUELS else 0)
                e_trans = st.selectbox("Transmission", TRANS, index=TRANS.index(row["Transmission"]) if row["Transmission"] in TRANS else 0)
            with c2:
                e_price = st.number_input("Expected Price (₹)", min_value=10000.0,
                                          value=float(row["Expected_Price"]), step=10000.0)
                e_km = st.number_input("KM Driven", min_value=0, value=int(row["Kilometres_Driven"]), step=1000)
                e_cond = st.selectbox("Condition", CONDITIONS,
                                      index=CONDITIONS.index(row["Condition"]) if row["Condition"] in CONDITIONS else 1)
                e_loc = st.text_input("Location", value=row.get("Registration_Location") or "")
                e_desc = st.text_area("Description", value=row.get("Description") or "", height=80)
            if st.form_submit_button("💾 Save Changes", use_container_width=True):
                payload = {
                    "listing_id": lid, "user_id": user_id,
                    "brand": e_brand, "model": e_model, "year": int(e_year),
                    "fuel_type": e_fuel, "transmission": e_trans,
                    "expected_price": float(e_price), "kilometres_driven": int(e_km),
                    "condition": e_cond, "registration_location": e_loc, "description": e_desc,
                }
                s, r = _api_post("/update_listing", payload)
                if s == 200 and r.get("success"):
                    st.success("Listing updated."); st.rerun()
                else:
                    st.error(r.get("message", "Update failed"))

    with tab_images:
        detail = _api_get("/listing_detail", listing_id=lid) or {}
        imgs = detail.get("images", [])
        if imgs:
            cols = st.columns(min(len(imgs), 4))
            for i, im in enumerate(imgs):
                with cols[i % len(cols)]:
                    st.image(_img_url(im["Image_Path"]), use_container_width=True)
        else:
            st.caption("No photos yet.")
        new_imgs = st.file_uploader(f"Add photos for #{lid}", type=["png", "jpg", "jpeg", "webp"],
                                    accept_multiple_files=True, key=f"img_{lid}")
        if new_imgs and st.button("Upload Photos", key=f"up_{lid}"):
            files = [("images", (f.name, f.getvalue())) for f in new_imgs]
            s, r = _api_post(f"/listings/{lid}/images", files=files, params={"user_id": user_id})
            if s == 200 and r.get("success"):
                st.success(r["message"]); st.rerun()
            else:
                st.error(r.get("message", "Upload failed"))

    with tab_delete:
        st.warning(f"Delete listing #{lid} permanently? Enquiries will also be removed.")
        if st.button("🗑️ Delete Listing", key=f"del_{lid}"):
            s, r = _api_post("/delete_listing", {"listing_id": lid, "user_id": user_id})
            if s == 200 and r.get("success"):
                st.success("Listing deleted."); st.rerun()
            else:
                st.error(r.get("message", "Delete failed"))


# =========================================================
# 4. INTERESTED BUYERS
# =========================================================
def interested_buyers_page():
    user_id = _user_id()
    if not user_id:
        st.warning("Please sign in.")
        return
    pl.lovable_header("Interested Buyers", "Enquiries received on your vehicle listings",
                      badge_text="Seller Hub")

    enquiries = _api_get("/enquiries", seller_id=user_id) or []
    if not enquiries:
        st.info("No enquiries yet. When buyers express interest in your listings, they will appear here.")
        return

    df = pd.DataFrame(enquiries)
    df["Vehicle"] = df["Brand"].fillna("") + " " + df["Model"].fillna("")
    df["Date"] = pd.to_datetime(df["Created_At"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M")
    df["Price"] = df["Expected_Price"].apply(_inr)

    view = df[["Enquiry_ID", "Buyer_Name", "Buyer_Email", "Vehicle", "Message", "Status", "Date", "Listing_ID"]]
    pl.render_data_table(view, caption="Buyer Enquiries", status_col="Status")

    st.write("")
    st.markdown("**Update enquiry status**")
    opts = {f"#{r['Enquiry_ID']} — {r['Buyer_Name']} re: {r['Brand']} {r['Model']}": r
            for _, r in df.iterrows()}
    sel = st.selectbox("Select enquiry", list(opts.keys()))
    enq = opts[sel]
    idx = ENQUIRY_STATUSES.index(enq["Status"]) if enq["Status"] in ENQUIRY_STATUSES else 0
    new_st = st.selectbox("Status", ENQUIRY_STATUSES, index=idx)
    if st.button("Update Enquiry Status", key=f"enq_{enq['Enquiry_ID']}"):
        s, r = _api_post("/update_enquiry_status",
                         {"enquiry_id": enq["Enquiry_ID"], "user_id": user_id, "status": new_st})
        if s == 200 and r.get("success"):
            st.success(r["message"]); st.rerun()
        else:
            st.error(r.get("message", "Failed"))
    st.caption("Buyer contact details are shared with you as the listing owner. Use them to reach out directly.")


# =========================================================
# 5. BUYER MARKETPLACE
# =========================================================
def buyer_marketplace_page():
    if st.session_state.get("view_listing_id"):
        listing_detail_page()
        return
    pl.lovable_header("Buyer Marketplace", "Discover vehicles listed by fellow AutoDrive members",
                      badge_text="Peer-to-Peer")

    params = {"status": "Active", "sort": "newest"}
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        q_brand = st.text_input("Brand", placeholder="e.g. BMW")
        q_model = st.text_input("Model", placeholder="e.g. 3 Series")
    with c2:
        f_year = st.slider("Year", 1990, 2030, (1990, 2030))
        f_fuel = st.selectbox("Fuel", ["All"] + FUELS)
    with c3:
        price_range = st.slider("Price (₹)", 0, 100000000, (0, 100000000), step=100000)
        f_trans = st.selectbox("Transmission", ["All"] + TRANS)
    with c4:
        f_loc = st.text_input("Location", placeholder="e.g. Mumbai")
        sort_opt = st.selectbox("Sort", ["newest", "price_low", "price_high", "year_new"],
                                format_func=lambda s: {"newest": "Newest", "price_low": "Price: Low → High",
                                                       "price_high": "Price: High → Low", "year_new": "Year: Newest"}[s])

    if q_brand:
        params["brand"] = q_brand
    params["min_year"], params["max_year"] = f_year
    params["min_price"], params["max_price"] = price_range
    params["sort"] = sort_opt
    if f_fuel != "All":
        params["fuel_type"] = f_fuel
    if f_trans != "All":
        params["transmission"] = f_trans
    if f_loc:
        params["location"] = f_loc

    listings = _api_get("/listings", **params) or []

    # client-side model text filter
    if q_model:
        listings = [l for l in listings if q_model.lower() in str(l.get("Model", "")).lower()]

    st.caption(f"{len(listings)} vehicle(s) found")

    if not listings:
        st.info("No listings match your filters. Try broadening the search or check back later.")
        return

    for i in range(0, len(listings), 3):
        cols = st.columns(3)
        for j, col in enumerate(cols):
            if i + j < len(listings):
                l = listings[i + j]
                with col:
                    _listing_card(l)


def _listing_card(l):
    img = _img_url(l.get("Cover_Image"))
    if img:
        try:
            st.image(img, use_container_width=True)
        except Exception:
            pass
    st.markdown(f"**{l.get('Brand','')} {l.get('Model','')}** `{l.get('Year','')}`")
    meta = " · ".join(filter(None, [
        f"{int(l['Kilometres_Driven']):,} km" if l.get("Kilometres_Driven") is not None else None,
        l.get("Fuel_Type"), l.get("Transmission"), l.get("Registration_Location"),
    ]))
    st.caption(meta)
    st.markdown(f"### {_inr(l.get('Expected_Price'))}")
    st.caption(f"Seller: {l.get('Seller_Name','—')} · {l.get('Enquiry_Count',0)} enquiry(ies)")

    if st.button("View Details", key=f"view_{l['Listing_ID']}", use_container_width=True):
        st.session_state["view_listing_id"] = l["Listing_ID"]
        st.rerun()


def listing_detail_page():
    lid = st.session_state.get("view_listing_id")
    if not lid:
        st.info("Select a listing from the marketplace.")
        return
    detail = _api_get("/listing_detail", listing_id=lid)
    if not detail or detail.get("success") is False:
        st.error("Listing not found or no longer available.")
        st.session_state.pop("view_listing_id", None)
        return

    if st.button("← Back to Marketplace"):
        st.session_state.pop("view_listing_id", None)
        st.rerun()

    st.markdown(f"## {detail.get('Brand')} {detail.get('Model')} {detail.get('Variant') or ''}")
    st.caption(f"Listed by **{detail.get('Seller_Name','—')}** · {detail.get('Status')} · "
               f"Posted {str(detail.get('Created_At',''))[:10]}")

    imgs = detail.get("images", [])
    if imgs:
        cols = st.columns(min(len(imgs), 3))
        for i, im in enumerate(imgs):
            with cols[i % 3]:
                st.image(_img_url(im["Image_Path"]), use_container_width=True)
    else:
        st.caption("No photos uploaded for this listing.")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Asking Price", _inr(detail.get("Expected_Price")))
        st.metric("Year", detail.get("Year"))
        st.metric("Kilometres", f"{int(detail.get('Kilometres_Driven') or 0):,} km")
    with c2:
        st.metric("Fuel", detail.get("Fuel_Type") or "—")
        st.metric("Transmission", detail.get("Transmission") or "—")
        st.metric("Owners", detail.get("Owners") or "—")
    with c3:
        st.metric("Condition", detail.get("Condition") or "—")
        st.metric("Location", detail.get("Registration_Location") or "—")
        st.metric("Engine", f"{detail.get('Engine_CC') or '—'} cc")

    st.markdown("**Condition details**")
    st.write(" · ".join(filter(None, [
        f"Exterior: {detail.get('Exterior_Condition')}",
        f"Interior: {detail.get('Interior_Condition')}",
        f"Scratches: {detail.get('Scratches')}",
        f"Dents: {detail.get('Dents')}",
        f"Tyres: {detail.get('Tyre_Condition')}",
        f"Engine: {detail.get('Engine_Condition')}",
        f"Accident: {detail.get('Accident_History')}",
        f"Service: {detail.get('Service_History')}",
    ])))

    if detail.get("Description"):
        st.markdown("**Description**")
        st.write(detail["Description"])

    # Interested / enquiry action
    st.divider()
    user_id = _user_id()
    if user_id and detail.get("Seller_ID") == user_id:
        st.info("This is your own listing — you cannot enquire on it.")
    elif detail.get("Status") != "Active":
        st.info("This listing is not currently active.")
    else:
        with st.form(f"enquire_{lid}"):
            msg = st.text_area("Send the seller a message", height=80,
                               placeholder="Hi, I'm interested in this vehicle. Is it still available?")
            if st.form_submit_button("💬 I'm Interested", use_container_width=True):
                s, r = _api_post("/create_enquiry",
                                 {"listing_id": lid, "buyer_id": user_id, "message": msg})
                if s == 200 and r.get("success"):
                    st.success("Enquiry sent! The seller has been notified.")
                    st.session_state.pop("view_listing_id", None)
                    st.rerun()
                else:
                    st.error(r.get("message", "Could not send enquiry"))


# =========================================================
# 6. NOTIFICATIONS
# =========================================================
def notifications_page():
    user_id = _user_id()
    if not user_id:
        st.warning("Please sign in.")
        return
    pl.lovable_header("Notifications", "Enquiry alerts and listing updates", badge_text="Inbox")

    data = _api_get("/notifications", user_id=user_id) or {}
    items = data.get("notifications", [])
    if not items:
        st.info("You're all caught up — no notifications.")
        return

    if data.get("unread", 0) > 0 and st.button("Mark all as read"):
        _api_post("/notifications/read", {"user_id": user_id})
        st.rerun()

    for n in items:
        read = bool(n.get("Is_Read"))
        icon = {"enquiry": "💬", "listing": "🚗"}.get(n.get("Notification_Type"), "🔔")
        prefix = "" if read else "**NEW** · "
        st.markdown(f"{prefix}{icon} {n.get('Message','')}  \n`{str(n.get('Created_At',''))[:16]}`")


# =========================================================
# 7. ADMIN MARKETPLACE
# =========================================================
def admin_marketplace_page():
    if st.session_state.get("role") != "admin":
        st.error("Admin access required.")
        return
    pl.lovable_header("Marketplace Admin", "Moderate user listings and view marketplace analytics",
                      badge_text="Moderation")

    admin_id = _user_id()
    stats = _api_get("/marketplace_stats") or {}

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        pl.lovable_stat_card("Total Listings", str(stats.get("total_listings", 0)), icon="📋")
    with c2:
        pl.lovable_stat_card("Active", str(stats.get("active_listings", 0)), icon="✅")
    with c3:
        pl.lovable_stat_card("Enquiries", str(stats.get("total_enquiries", 0)), icon="💬")
    with c4:
        pl.lovable_stat_card("Avg Asking Price", _inr(stats.get("avg_asking_price", 0)), icon="💰")

    st.write("")
    left, right = st.columns(2)
    with left:
        st.markdown("**Listings by brand**")
        tb = stats.get("top_brands") or []
        if tb:
            fig = px.bar(pd.DataFrame(tb), x="count", y="brand", orientation="h",
                         color="count", color_continuous_scale=["#3b82f6", "#38bdf8"],
                         labels={"count": "Listings", "brand": "Brand"})
            fig.update_layout(template="plotly_dark", height=280, margin=dict(l=10, r=10, t=10, b=10),
                              coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.caption("No listings yet.")
    with right:
        st.markdown("**Listing status distribution**")
        sd = stats.get("status_distribution") or []
        if sd:
            fig2 = px.pie(pd.DataFrame(sd), names="status", values="count", hole=0.55,
                          color_discrete_sequence=["#3b82f6", "#10b981", "#f59e0b", "#94a3b8", "#ef4444"])
            fig2.update_layout(template="plotly_dark", height=280, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
        else:
            st.caption("No listings yet.")

    st.write("")
    st.markdown("**Moderation queue**")
    listings = _api_get("/listings", status="all") or []
    if not listings:
        st.info("No user listings to moderate.")
        return
    mdf = pd.DataFrame(listings)
    mdf["Price"] = mdf["Expected_Price"].apply(_inr)
    view = mdf[["Listing_ID", "Brand", "Model", "Year", "Price", "Status", "Seller_Name"]].rename(
        columns={"Listing_ID": "ID", "Seller_Name": "Seller"})
    pl.render_data_table(view, caption="All User Listings", status_col="Status")

    opts = {f"#{r['Listing_ID']} — {r['Brand']} {r['Model']} [{r['Status']}]": r
            for _, r in mdf.iterrows()}
    sel = st.selectbox("Select listing to moderate", list(opts.keys()))
    item = opts[sel]
    action = st.selectbox("Set status", ["Pending Approval", "Active", "Rejected"])
    if st.button("Apply Moderation", key=f"mod_{item['Listing_ID']}"):
        s, r = _api_post("/admin_moderate_listing",
                         {"listing_id": item["Listing_ID"], "admin_id": admin_id, "status": action})
        if s == 200 and r.get("success"):
            st.success(r["message"]); st.rerun()
        else:
            st.error(r.get("message", "Moderation failed"))
