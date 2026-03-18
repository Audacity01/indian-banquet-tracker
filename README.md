# Indian Banquet Tracker

A full-stack application to manage Indian banquet events, vendor biddings, costs, and price analysis.

## Tech Stack

- **Frontend**: React 18 + Vite + Recharts
- **Backend**: Python FastAPI + SQLAlchemy
- **Database**: SQL Server

## Features

- **Events Management** — Create and manage banquet events (weddings, receptions, etc.)
- **Vendor Management** — Track vendors by category with ratings and contact info
- **Biddings Management** — Submit, accept, reject, and negotiate vendor bids
- **Cost Management** — Track estimated vs actual costs with payment status
- **Price Analysis** — Charts and comparisons for bid analysis across categories and vendors
- **Dashboard** — Overview with key metrics, cost breakdowns, and charts

---

## Setup Instructions

### 1. Database Setup

1. Open SQL Server Management Studio (SSMS)
2. Run the SQL script:
   ```sql
   -- Just create the database; tables are auto-created by the backend
   CREATE DATABASE IndianBanquetTracker;
   ```
   Or run `backend/setup_db.sql`.

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure connection string
# Copy .env.example to .env and update with your SQL Server credentials:
copy .env.example .env       # Windows
# cp .env.example .env       # Mac/Linux
```

Edit `.env` with your SQL Server details:
```
DB_SERVER=localhost
DB_NAME=IndianBanquetTracker
DB_USERNAME=sa
DB_PASSWORD=YourActualPassword
DB_DRIVER=ODBC Driver 17 for SQL Server
```

> **Note**: If using Windows Authentication, update `config.py` to use `Trusted_Connection=yes` instead of username/password.

Start the backend:
```bash
python main.py
```

The API will be running at `http://localhost:8000`. API docs at `http://localhost:8000/docs`.

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

The frontend will be running at `http://localhost:3000`.

---

## API Endpoints

| Resource   | Endpoints                          |
|------------|------------------------------------|
| Events     | `GET/POST /api/events/`, `GET/PUT/DELETE /api/events/{id}` |
| Vendors    | `GET/POST /api/vendors/`, `GET/PUT/DELETE /api/vendors/{id}` |
| Bids       | `GET/POST /api/bids/`, `GET/PUT/DELETE /api/bids/{id}` |
| Costs      | `GET/POST /api/costs/`, `GET/PUT/DELETE /api/costs/{id}` |
| Analytics  | `GET /api/analytics/dashboard`, `/price-analysis`, `/vendor-comparison`, `/cost-breakdown` |

## Project Structure

```
indian-banquet-tracker/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # DB connection config (reads .env)
│   ├── database.py          # SQLAlchemy engine & session
│   ├── models.py            # DB models (Event, Vendor, Bid, Cost)
│   ├── schemas.py           # Pydantic schemas
│   ├── requirements.txt
│   ├── setup_db.sql
│   ├── .env.example
│   └── routes/
│       ├── events.py
│       ├── vendors.py
│       ├── bids.py
│       ├── costs.py
│       └── analytics.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        ├── services/
        │   └── api.js
        └── pages/
            ├── Dashboard.jsx
            ├── Events.jsx
            ├── Vendors.jsx
            ├── Bids.jsx
            ├── Costs.jsx
            └── PriceAnalysis.jsx
```
