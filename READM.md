Smart Warehouse Management System – Backend

Overview

A Django REST Framework backend for managing warehouse locations, inventory, shuttle status, user roles, and occupancy history.

Technology Stack

- Python
- Django
- Django REST Framework
- SQLite
- Token Authentication

Features

- User authentication
- Role-based access control (Admin, Auditor, Technician)
- Warehouse location tracking
- Pallet loading and unloading
- Shuttle status monitoring
- Warehouse occupancy dashboard
- Historical occupancy data
- User creation and password management

Installation

1. Clone the repository.

2. Create and activate a Python virtual environment.

3. Install dependencies:
   
   "pip install -r requirements.txt"

4. Run migrations:
   
   "python manage.py migrate"

5. Configure the required environment variables.

6. Create demo users:
   
   "python manage.py seed_demo"

7. Start the server:
   
   "python manage.py runserver"

API Base URL

https://warehouse-management-api-v8x2.onrender.com/api/

Authentication

Use the login endpoint:

"POST /api/auth/login/"

Pass the returned token in the Authorization header:

"Authorization: Token <your-token>"

User Roles

- Admin: User and warehouse management.
- Auditor: Read-only warehouse and dashboard access.
- Technician: Inventory loading and unloading.

Environment Variables

Configure SECRET_KEY, DEBUG, ALLOWED_HOSTS, SQLITE_PATH, and the EVAL demo-user credentials before running the application.
