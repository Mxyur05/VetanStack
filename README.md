

https://github.com/user-attachments/assets/1fc5dcbb-8d26-417c-ab92-c055bbd8bd34

# VetanStack

A full-stack HR, attendance, and payroll management suite built with **Python**, **Flask**, and **MySQL / SQLite**, designed around a responsive desktop-style window interface with an integrated employee self-service portal and instant LAN mobile access.

---

## Key Features

- **Desktop-Style Window Workspace:** Glassmorphic macOS-inspired window shell with persistent maximize state across routes, a 50% transparency toggle on the yellow window control, and live animated wallpaper controls.
- **Role-Based Authentication & Employee Portal:** Hardened session authentication separating Admin/HR operations from the Employee Self-Service Portal.
- **Employee Lifecycle Management:** Add, update, and review employee profiles and historical records from a unified directory.
- **IST-Aware Attendance Tracking:** Log, review, and edit daily employee attendance normalized to Indian Standard Time (IST).
- **Automated Payroll & Printable Payslips:** Calculate salaries, maintain historical payroll records, generate downloadable/printable payslips, and view summary reports.
- **Instant LAN Mobile Access:** Built-in **Open on Phone** QR generator (`/api/lan-url`) that detects the host machine's local IPv4 address so mobile devices on the same Wi-Fi or hotspot can connect immediately.

---

## Tech Stack

- **Backend:** Python 3, Flask, Waitress (WSGI server)
- **Database:** MySQL (`mysql-connector-python`) and SQLite (`setup_sqlite.py`)
- **Frontend:** HTML5, Jinja2 Templates, Vanilla CSS & JavaScript
- **Configuration:** `python-dotenv`

---

## Project Structure

    VetanStack/
    ├── app.py                  # Core Flask application, routes, auth, and LAN API
    ├── run_prod.py             # Production WSGI server entrypoint (0.0.0.0:5000)
    ├── setup_sqlite.py         # Local SQLite database initialization helper
    ├── requirements.txt        # Python dependencies
    ├── static/
    │   ├── css/style.css       # Desktop window layout, themes, and responsive styles
    │   └── js/                 # Live wallpaper and navigation UI guards
    └── templates/              # Jinja2 templates (dashboard, portal, payroll, payslips)

---

## Local Setup & Running

1. **Clone the repository**

       git clone https://github.com/Mxyur05/VetanStack.git
       cd VetanStack

2. **Create and activate a virtual environment**

       python -m venv .venv
       .\.venv\Scripts\Activate.ps1

3. **Install dependencies**

       pip install -r requirements.txt

4. **Configure environment variables**

   Create a `.env` file in the project root with your database and application secret settings (or run `python setup_sqlite.py` to initialize a local SQLite database without MySQL):

       SECRET_KEY=your_secret_key
       DB_HOST=localhost
       DB_USER=root
       DB_PASSWORD=your_password
       DB_NAME=payroll_db

5. **Start the server**

       python run_prod.py

   Open `http://127.0.0.1:5000` on your computer, or click **Open on Phone** in the bottom-right corner to scan the LAN QR code on your mobile device.
