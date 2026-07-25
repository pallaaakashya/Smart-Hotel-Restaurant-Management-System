# Smart Hotel & Restaurant Management System (with Face Recognition Billing)

A Flask + SQLite hotel & restaurant management system covering all 20 modules:
dashboard, restaurant settings, room management & dynamic pricing, customer
check-in with webcam face capture/recognition, restaurant menu & orders,
hotel/restaurant billing with PDF + QR bills (with customer photo printed on
the bill), bill history search, room availability, inventory with low-stock
alerts, employee management & attendance, role-based login, reports with
charts, receipt customization, and backup/export.

## 1. Install

Requires Python 3.10+.

```bash
cd hotel_management
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Run

```bash
python3 app.py
```

Open **http://127.0.0.1:5000** in your browser.

## 3. Login

The database and two default accounts are created automatically on first run:

| Username   | Password       | Role       |
|------------|----------------|------------|
| admin      | admin123       | admin      |
| reception  | reception123   | reception  |

**Change these passwords (or add real staff accounts) before real use** —
edit them directly in the `users` table, or add an admin-only "manage users"
page if you want one (not included yet).

## 4. Face recognition — how it actually works here

The original spec called for the `face_recognition` (dlib) library. That
library needs a C++ compiler + cmake to build and is genuinely painful to
install on a typical front-desk Windows PC. This project instead uses
**OpenCV's own Haar Cascade face detector + LBPH face recognizer**
(`utils/face_utils.py`), which ships inside `opencv-contrib-python` — no
extra system dependencies, and the SAME end result: capture a guest's photo
once, and the "Check Returning Guest" button on the check-in page will
recognize them automatically on a future visit.

If you'd still rather use `face_recognition`/dlib, install it separately
(`pip install face_recognition`, plus `cmake` and a C++ build toolchain) and
swap the internals of `enroll_face()` / `recognize_face()` in
`utils/face_utils.py` — no other file needs to change.

## 5. QR codes on bills

The `qrcode` package is listed in `requirements.txt` and used automatically
if installed. If it's ever missing at runtime, the PDF bill falls back to
printing the bill's link as plain text instead of a scannable code, so the
app never crashes either way.

## 6. Project structure

```
hotel_management/
├── app.py                     # Flask app factory + entrypoint
├── requirements.txt
├── database/
│   └── schema.sql             # SQLite schema (auto-run on first launch)
├── routes/                    # One blueprint per module
│   ├── auth.py                 (login / logout / role check)
│   ├── dashboard.py
│   ├── restaurant_settings.py
│   ├── rooms.py                (room CRUD + dynamic pricing)
│   ├── customers.py            (check-in + webcam face capture/recognition)
│   ├── menu.py
│   ├── orders.py
│   ├── billing.py              (bill calc + PDF/QR generation + history)
│   ├── reports.py
│   ├── employees.py            (+ attendance)
│   ├── inventory.py
│   └── backup.py               (zip export of DB + uploads + bills)
├── utils/
│   ├── db.py                   (sqlite helpers)
│   ├── face_utils.py           (OpenCV detection/recognition)
│   ├── pdf_utils.py             (ReportLab bill layout)
│   └── qr_utils.py
├── templates/                  # Jinja2 templates, one per page
├── static/
│   ├── css/style.css           (dark/light theme, cards, badges, tables)
│   ├── js/main.js               (theme toggle)
│   ├── uploads/                 (room, customer, menu, logo images)
│   ├── face_data/                (LBPH model + labels — created at runtime)
│   └── bills/                    (generated PDF bills + QR codes)
└── backups/                     (zip backups land here)
```

## 7. Things you'll likely want to extend next

- A "manage users" admin page (currently only seeded via the DB directly).
- Per-role page restrictions (the `require_roles()` helper in
  `routes/auth.py` is written but not yet wired onto individual routes —
  everything is currently open to any logged-in user).
- Linking a restaurant order directly into a bill's Food Bill field
  automatically (right now you total it up and enter it manually on the
  billing form — the open orders are listed there as a reference).
- MySQL support (swap `utils/db.py`'s sqlite3 calls for a MySQL driver;
  the schema is plain SQL and translates over with minor tweaks).
