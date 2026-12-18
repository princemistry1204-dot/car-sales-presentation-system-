# AutoDrive — Car Sales Prediction System

A full-stack automotive platform combining a showroom Vehicle Management
System, a peer-to-peer used-car marketplace, and two machine-learning
modules (sales-demand forecasting and AI resale-price estimation).

## Features

- **Showroom operations** — vehicle inventory, customers, employees,
  bookings and payments with full CRUD via a Flask REST API.
- **Peer-to-peer marketplace** — users list vehicles for sale, upload
  photos, browse listings, send enquiries, and receive notifications;
  admins can moderate listings.
- **AI Demand Forecasting** — Random Forest model predicting future
  booking demand per showroom vehicle.
- **AI Price Estimator** — Random Forest / Gradient Boosting model
  estimating used-car resale value with explanations and ranges.
- **Role-based access** — admin (showroom) and buyer (marketplace) roles
  with separate navigation.

## Tech Stack

| Layer     | Technology                                   |
|-----------|----------------------------------------------|
| Frontend  | Streamlit (dark "Lovable" design system)     |
| Backend   | Flask REST API (blueprints)                  |
| Database  | SQLite (`database/cars.db`)                  |
| ML        | scikit-learn, joblib, pandas, numpy          |
| Charts    | Plotly                                       |

## Project Structure

```
Car-Sales-Prediction-System/
├── frontend/
│   ├── app.py                      # Streamlit entry point + sidebar routing
│   ├── views/
│   │   ├── login.py              # Buyer/admin login & registration
│   │   ├── dashboard.py          # Admin dashboard & inventory analytics
│   │   ├── prediction.py         # AI demand prediction center
│   │   ├── car_inventory.py      # Vehicle CRUD UI
│   │   ├── operations.py         # Customer/employee/booking/payment UI
│   │   ├── buyer.py              # Buyer portal pages
│   │   └── marketplace.py        # Marketplace + AI price estimator UI
│   ├── components/
│   │   └── page_layout.py        # Design system, cards, tables, headers
│   └── assets/                   # images/ and styles/ (reserved)
├── backend/
│   ├── controller.py             # Flask app factory & /uploads route
│   ├── routes/
│   │   ├── auth_routes.py        # /register, /login
│   │   ├── car_routes.py         # Showroom CRUD + marketplace endpoints
│   │   └── prediction_routes.py  # /predict_*, /estimate_price
│   ├── services/
│   │   ├── car_service.py        # Showroom CRUD & read queries
│   │   ├── marketplace_service.py# Listings, enquiries, notifications
│   │   └── prediction_service.py # API payload → ML feature mapping
│   └── config/settings.py        # Host/port, upload limits
├── database/
│   ├── cars.db                   # SQLite database
│   ├── db_connection.py          # Shared connection helper (DB_PATH)
│   └── schema.py                 # create_tables() + seed data
├── machine_learning/
│   ├── preprocessing/            # ml_data_prep.py, price_data_prep.py
│   ├── training/                 # ml_trainer.py, price_trainer.py
│   ├── prediction/               # ml_predictor.py, price_predictor.py
│   ├── models/                   # *.joblib trained models & metrics
│   └── datasets/                 # (reserved for exported datasets)
├── auth/authentication.py        # register() / login() handlers
├── utils/
│   ├── helpers.py                # API_BASE_URL, currency formatting
│   └── validators.py             # Email/password validation
├── tests/                        # pytest suite
├── docs/screenshots/             # UI screenshots
├── .env.example
├── requirements.txt
├── run.py                        # Launches backend + frontend
└── README.md
```

## Installation

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) configure environment
copy .env.example .env
```

The SQLite database (`database/cars.db`) is created and seeded
automatically on first run — no manual setup needed.

## Running the Application

**Option A — both at once:**

```powershell
python run.py
```

**Option B — separately:**

```powershell
# Terminal 1 — Flask backend  → http://127.0.0.1:5000
python backend/controller.py

# Terminal 2 — Streamlit frontend → http://localhost:8501
streamlit run frontend/app.py
```

### Retrain ML models (optional)

```powershell
python -m machine_learning.training.ml_trainer       # demand model
python -m machine_learning.training.price_trainer    # resale price model
```

## Demo Logins

| Role  | Email                  | Password  |
|-------|------------------------|-----------|
| Admin | `admin@autodrive.com`  | `admin123`|
| Buyer | `buyer@example.com`    | `buyer123`|

Buyers can also sign in with **Google** (OAuth 2.0) — accounts are created
automatically on first sign-in. See `.env.example` for the required
`GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` setup. New buyer accounts can
also self-register with email + password from the login page.

## Tests

```powershell
pytest tests/
```

## Configuration

All environment variables are documented in `.env.example`:

- `FLASK_HOST`, `FLASK_PORT`, `FLASK_DEBUG` — backend server
- `STREAMLIT_PORT` — frontend port
- `API_BASE_URL` — API base URL used by the Streamlit frontend
  (change this when the backend runs on a different host)
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` — Google Sign-In OAuth
  credentials (authorized redirect URI:
  `http://127.0.0.1:5000/auth/google/callback`)
- `STREAMLIT_URL` — Streamlit app URL the backend redirects to after
  Google sign-in

## Notes & Known Deviations

- `frontend/components/` contains a single cohesive design-system module
  (`page_layout.py`) rather than separate navbar/sidebar/charts files —
  the original UI is a single Streamlit CSS/HTML module and was kept
  intact to preserve the design.
- `frontend/assets/` is reserved for future static assets; all current
  styling is injected via `page_layout.py`.
- Uploaded listing images are stored in `uploads/` at the project root
  and served by Flask at `/uploads/<filename>`.
