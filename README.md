# CaptureMoments – AWS-Powered Photographer Booking System

A beginner-friendly, responsive web application built with **HTML, CSS, JavaScript**, and **Python Flask**.

> **Note:** This version runs completely locally using JSON files (`data/users.json`, `data/bookings.json`, `data/contacts.json`). AWS services (EC2, DynamoDB, SNS, IAM, CloudWatch) will be integrated in later steps.

## Project Structure

```
CaptureMoment-AWS-PowerPhotographer/
├── backend/
│   ├── __init__.py
│   ├── app.py              # Flask routes & server configuration
│   └── storage.py          # Local JSON storage helpers (ready for DynamoDB later)
├── frontend/
│   ├── templates/          # Jinja2 HTML pages (Home, About, Gallery, Profiles, Booking, Auth, Contact)
│   └── static/
│       ├── css/style.css   # Responsive styling
│       ├── js/main.js      # Interactive menu, lightbox, filters, live price calculator
│       └── images/         # Local photography assets
├── data/                   # Auto-created JSON storage files
├── requirements.txt        # Python dependencies (Flask)
└── run.py                  # Application entry point
```

## How to Run Locally

1. **Activate the virtual environment** (already created in `venv/`):
   ```bash
   source venv/bin/activate
   ```
   *(If setting up fresh on another machine: `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`)*

2. **Start the Flask server**:
   ```bash
   python3 run.py
   ```

3. **Open in your browser**:
   Visit [http://127.0.0.1:5000](http://127.0.0.1:5000)
