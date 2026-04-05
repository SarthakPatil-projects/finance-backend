# Finance Data Processing and Access Control Backend

A RESTful backend API for a Finance Dashboard system built with **Flask** and **MySQL**. The system supports user role management, financial record operations, dashboard analytics, and role-based access control.

---

## Tech Stack

- **Language:** Python
- **Framework:** Flask
- **Database:** MySQL
- **ORM:** Flask-SQLAlchemy
- **Authentication:** JWT (JSON Web Tokens) via Flask-JWT-Extended
- **Password Hashing:** Flask-Bcrypt

---

## Project Structure
finance-backend/
├── app/
│   ├── init.py          # App factory and extensions
│   ├── models.py            # Database models
│   ├── auth/
│   │   └── routes.py        # Register and login endpoints
│   ├── users/
│   │   └── routes.py        # User management endpoints
│   ├── records/
│   │   └── routes.py        # Financial records endpoints
│   ├── dashboard/
│   │   └── routes.py        # Dashboard summary endpoints
│   └── middleware/
│       └── role_required.py # Role based access control
├── config.py                # Configuration
├── run.py                   # Entry point
└── requirements.txt         # Dependencies

---

## Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/finance-backend.git
cd finance-backend
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create MySQL database
```sql
CREATE DATABASE finance_db;
```

### 5. Configure database
Edit `config.py` and set your MySQL credentials:
```python
SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:yourpassword@localhost/finance_db"
```

### 6. Run the server
```bash
python run.py
```

Server runs at `http://127.0.0.1:5000`

---

## Roles and Permissions

| Action | Viewer | Analyst | Admin |
|--------|--------|---------|-------|
| View records | ✅ | ✅ | ✅ |
| View dashboard summary | ✅ | ✅ | ✅ |
| View recent activity | ✅ | ✅ | ✅ |
| Create records | ❌ | ✅ | ✅ |
| Update records | ❌ | ✅ | ✅ |
| Delete records | ❌ | ❌ | ✅ |
| View category breakdown | ❌ | ✅ | ✅ |
| View monthly trends | ❌ | ✅ | ✅ |
| Manage users | ❌ | ❌ | ✅ |

---

## API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login and get JWT token |

### Users
| Method | Endpoint | Description | Role |
|--------|----------|-------------|------|
| GET | `/api/users/` | Get all users | Admin |
| GET | `/api/users/me` | Get own profile | All |
| GET | `/api/users/<id>` | Get user by ID | Admin |
| PUT | `/api/users/<id>` | Update user role or status | Admin |
| DELETE | `/api/users/<id>` | Delete a user | Admin |

### Financial Records
| Method | Endpoint | Description | Role |
|--------|----------|-------------|------|
| POST | `/api/records/` | Create a record | Admin, Analyst |
| GET | `/api/records/` | Get all records with filters | All |
| GET | `/api/records/<id>` | Get single record | All |
| PUT | `/api/records/<id>` | Update a record | Admin, Analyst |
| DELETE | `/api/records/<id>` | Soft delete a record | Admin |

### Dashboard
| Method | Endpoint | Description | Role |
|--------|----------|-------------|------|
| GET | `/api/dashboard/summary` | Total income, expenses, balance | All |
| GET | `/api/dashboard/by-category` | Category wise breakdown | Analyst, Admin |
| GET | `/api/dashboard/monthly-trends` | Monthly income and expense trends | Analyst, Admin |
| GET | `/api/dashboard/recent-activity` | Last 10 transactions | All |

---

## Request and Response Examples

### Register
**POST** `/api/auth/register`
```json
{
  "name": "Sarthak",
  "email": "admin@finance.com",
  "password": "admin123",
  "role": "admin"
}
```

### Login
**POST** `/api/auth/login`
```json
{
  "email": "admin@finance.com",
  "password": "admin123"
}
```
Response includes a JWT token. Pass it in all subsequent requests as:
Authorization: Bearer <token>

### Create Financial Record
**POST** `/api/records/`
```json
{
  "amount": 50000,
  "type": "income",
  "category": "Salary",
  "date": "2024-04-01",
  "notes": "Monthly salary"
}
```

### Filter Records
**GET** `/api/records/?type=expense&category=Food&start_date=2024-01-01&end_date=2024-12-31&page=1&per_page=10`

### Dashboard Summary Response
```json
{
  "total_income": 70000.0,
  "total_expenses": 25000.0,
  "net_balance": 45000.0
}
```

---

## Features

- JWT based authentication
- Role based access control with three roles: viewer, analyst, admin
- Financial records with full CRUD operations
- Soft delete for records
- Filtering by type, category, and date range
- Pagination for record listing
- Dashboard APIs for summary, category breakdown, monthly trends, and recent activity
- Input validation and proper error responses with HTTP status codes
- Password hashing using bcrypt

---

## Assumptions Made

- Roles are fixed as viewer, analyst, and admin
- Soft delete is used for records so data is never permanently lost
- JWT tokens expire after 15 minutes for security
- Amount must always be a positive number
- Date format is strictly YYYY-MM-DD
- An admin can manage all users and records
- An analyst can create and update records but cannot delete
- A viewer has read only access

---

## Tradeoffs

- Used MySQL over SQLite for a more realistic production setup
- Chose JWT over session based auth for stateless API design
- Soft delete preferred over hard delete to preserve financial history