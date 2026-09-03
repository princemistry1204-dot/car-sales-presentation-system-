---

I will create a `PROJECT_CONTEXT.md` file that documents the overall architecture, database schema, and the newly integrated AI Prediction System.

```markdown
# AutoDrive - Project Context

## 📌 Overview
AutoDrive is a premium Vehicle Management System designed for automotive showrooms. It provides a comprehensive suite of tools for managing vehicle inventory, customer relationships, employee staffing, and financial transactions (bookings and payments).

## 🏗️ Architecture
The project follows a decoupled client-server architecture:
- **Backend**: Flask (Python) - Acts as the REST API, handling business logic and database interactions.
- **Frontend**: Streamlit (Python) - Provides a high-end, dark-themed administrative and buyer dashboard.
- **Database**: SQLite (`cars.db`) - Stores all relational data.

## 🗄️ Database Schema
- **`users`**: Authentication and role-based access (Admin/User).
- **`cars`**: Vehicle inventory including Brand, Model, Year, Fuel Type, Price, and Status.
- **`customer`**: Buyer profiles and contact information.
- **`employees`**: Showroom staff and their designations.
- **`booking`**: Records of car reservations, linking customers, vehicles, and employees.
- **`payment`**: Financial transaction details linked to bookings.

## 🤖 AI Prediction System
A modular Machine Learning extension designed to forecast vehicle demand.
- **Logic**: Uses a `RandomForestRegressor` to predict future booking counts.
- **Features**: Analyzes Brand, Model, Year, Fuel Type, Price, and historical booking/cancellation data.
- **Outputs**: 
    - **Predicted Count**: Estimated bookings for the next period.
    - **Demand Level**: Classified as LOW (0-2), MEDIUM (3-5), or HIGH (6+).
    - **AI Recommendation**: Actionable business advice based on demand.
- **Metrics**: Tracked via R², MAE, and RMSE to ensure model reliability.

## 🎨 UI/UX Design
The system implements a "Premium Automotive" aesthetic:
- **Theme**: Deep dark backgrounds with radial gradients.
- **Accents**: Blue glow effects, linear gradients, and animated background grids.
- **Components**: High-contrast stat cards, interactive Plotly charts, and responsive layouts.
```