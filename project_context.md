# AutoDrive - Project Context

## 📌 Overview
AutoDrive is a premium automotive platform combining a showroom Vehicle Management System with a peer-to-peer used-car marketplace and two separate ML modules:

- **Showroom operations**: vehicle inventory, customers, employees, bookings, payments.
- **Peer-to-peer marketplace**: registered users list their own vehicles, browse other users' listings, and send enquiries.
- **AI Demand Forecasting**: predicts future booking demand per showroom vehicle (Random Forest).
- **AI Price Estimator**: estimates resale value of used vehicles (Random Forest / Gradient Boosting).

## 🏗️ Architecture
- **Backend**: Flask (`controller.py`) - REST API on `http://127.0.0.1:5000`. Business logic lives in `insert.py`, `update.py`, `delete.py`, `SelecT.py`, `marketplace.py` (marketplace/enquiries/notifications), `ml_predictor.py` (demand), `price_predictor.py` (resale price).
- **Frontend**: Streamlit (`frontend.py` router + `inputs.py` showroom/admin views + `marketplace_ui.py` marketplace views + `login.py` auth + `page_layout.py` design system).
- **Database**: SQLite (`cars.db`). `create.create_tables()` creates all tables and safely migrates older DBs (runs at import in both Flask and Streamlit).
- **ML assets**: `vehicle_demand_model.joblib`, `preprocessing_pipeline.joblib`, `model_metrics.joblib` (demand); `price_model.joblib`, `price_pipeline.joblib`, `price_metrics.joblib` (resale price).

## 🗄️ Database Schema
- **`users`**: Authentication and role-based access (`admin` / `user`).
- **`cars`**: Showroom vehicle inventory (Brand, Model, Year, Fuel_Type, Price, Status).
- **`customer`**: Buyer profiles linked to `users` via `User_ID`.
- **`employees`**: Showroom staff.
- **`booking` / `payment`**: Reservations and transactions.
- **`vehicle_listings`** *(new)*: user-to-user listings — seller, specs, pricing, full condition fields, photos metadata, status (`Active`/`Paused`/`Sold`/`Pending Approval`/`Rejected`), timestamps. FK → `users.id`.
- **`listing_images`** *(new)*: photo paths per listing, FK → `vehicle_listings` (cascade).
- **`buyer_enquiries`** *(new)*: buyer→seller enquiries with message + status (`New`/`Contacted`/`Negotiating`/`Accepted`/`Rejected`). `UNIQUE(Listing_ID, Buyer_ID)` prevents duplicates.
- **`notifications`** *(new)*: in-app alerts (enquiry received, status updates, moderation results).

## 🔐 Security & Authorization
- All marketplace mutations verify ownership server-side: `Seller_ID` must equal the caller's `user_id` (admins may moderate via `users.role` check). Frontend hiding is never the only protection.
- Enquiries require a registered `user` account, block self-enquiry and non-Active listings, and are deduplicated per buyer+listing.
- Image uploads: extension whitelist (png/jpg/jpeg/webp/gif), 5 MB limit, UUID filenames, max 8 per listing, served via `/uploads/<file>`.
- All SQL is parameterized; HTTP status codes are returned consistently (400/403/404/409/500).

## 📊 Dashboard (Live Data)
All dashboard values and charts are computed from live API data — no hardcoded sample data is displayed when the backend/DB is empty (empty states are shown instead):
- **Stat cards**: cars in stock, registered customers, completed-payment revenue, sold/total conversion — all from `/get_showroom_metrics` + `/get_customers`.
- **Sales vs bookings chart**: real `/get_bookings` rows aggregated monthly (last 7 months).
- **Fuel type mix donut**: live `/get_cars` fuel distribution (sold units preferred).
- **Inventory analytics** *(new)*: vehicles by brand, inventory by year, average price by brand, fleet status distribution, monthly revenue from completed payments.
- **Recent bookings table**: live `/select` join (customer, vehicle, amount, status, agent).
- **Buyer dashboard**: purchased-cars stats + live purchases-by-brand chart.

## 🤖 AI Prediction System (Vehicle Demand)
Separate from the price estimator — predicts future booking counts per showroom vehicle.
- **Model**: `RandomForestRegressor` (`vehicle_demand_model.joblib` + `preprocessing_pipeline.joblib`).
- **Features**: Brand, Model, Year, Fuel_Type, Price, historical bookings, cancellations, avg booking amount.
- **Outputs**: predicted count, demand level (LOW/MEDIUM/HIGH), demand %, recommendation.
- **Metrics**: R²/MAE/RMSE from `model_metrics.joblib`, shown live on the AI Prediction Center. Retrain via `python ml_trainer.py`.

### AI Prediction Center (Fully Dynamic)
- Accuracy cards, demand-by-model bar chart, recommendation cards — all live from `/predict_all_cars`.
- Custom Vehicle Demand Estimator calls `ml_predictor.predict_demand()` with real feature dicts.
- No synthetic prediction fallback: model errors surface as explicit error states.

### AI Used-Car Price Estimator (Resale Valuation) *(new)*
- **Files**: `price_data_prep.py`, `price_trainer.py`, `price_predictor.py` → `price_model.joblib`, `price_pipeline.joblib`, `price_metrics.joblib`.
- **Endpoints**: `POST /estimate_price`, `GET /price_model_metrics`.
- **Model**: best of RandomForestRegressor / GradientBoostingRegressor by validation R² (current: GBR, R²=0.996 on holdout). Features: brand, model, year→age (current year, dynamic), fuel, transmission, engine CC, original price, km, owners, and condition inputs (overall/exterior/interior, scratches, dents, tyres, engine, accident, service history).
- **Output**: point estimate, ~80% min–max range, depreciation %, vehicle age, condition assessment, key-factor explanations, comparable active listings, model metrics + confidence.
- **Data honesty**: the showroom DB has no historical resale transactions, so training combines real `vehicle_listings` asking prices with simulated used-car records derived from showroom prices (documented depreciation assumptions). Every prediction returns a `data_note`; retrain with `python price_trainer.py` as real listings grow.

## 🏪 Peer-to-Peer Marketplace *(new)*
- **Backend**: `marketplace.py` — endpoints `/listings`, `/my_listings`, `/listing_detail`, `/create_listing`, `/update_listing`, `/delete_listing`, `/set_listing_status`, `/admin_moderate_listing`, `/listings/<id>/images`, `/enquiries`, `/create_enquiry`, `/update_enquiry_status`, `/notifications`, `/notifications/read`, `/marketplace_stats`.
- **Frontend** (`marketplace_ui.py`):
  - **Sell Your Car**: full spec/condition form, AI price-estimate advice (below/within/above market range), photo upload, "Publish Vehicle Listing".
  - **My Listed Cars**: status management (Active/Paused/Sold), edit, photos, delete, enquiry counts.
  - **Interested Buyers**: enquiry list with buyer name/email, vehicle, message, date; status updates notify the buyer.
  - **Buyer Marketplace**: filters (brand, model, year, price, km, fuel, transmission, location, condition), sort (newest/price/year), listing cards, detail page, "I'm Interested" enquiry flow.
  - **Notifications**: in-app inbox with unread count.
  - **Marketplace Admin**: moderation queue + live analytics (listings by brand, status donut, totals).
- **Buyer sidebar**: My Purchased Cars, Showroom Fleet, Buyer Marketplace, Sell Your Car, My Listed Cars, Interested Buyers, AI Price Estimator, Notifications, Showroom Performance.
- **Admin sidebar** adds: AI Price Estimator, Marketplace Admin.

## 🎨 UI/UX Design
"Premium Automotive" dark theme via `page_layout.py`:
- Deep charcoal/navy surfaces, electric-blue accents, Sora/Inter typography, gradient halos.
- Components: stat cards, status pills, vehicle/prediction cards, styled data tables, consistent page headers (`lovable_header`).

## 🚀 Running the Project
```powershell
# Terminal 1 - Flask backend
python controller.py            # http://127.0.0.1:5000

# Terminal 2 - Streamlit frontend
streamlit run frontend.py       # http://localhost:8501

# Optional - retrain ML models
python ml_trainer.py            # demand model
python price_trainer.py         # resale price model
```

Demo logins: `admin`/`admin123` (admin), `buyer`/`buyer123` (user). New users self-register.
