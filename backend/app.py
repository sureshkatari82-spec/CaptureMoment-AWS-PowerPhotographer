"""
app.py - Main Flask backend for CaptureMoments.

This file connects our HTML templates (in `frontend/templates/`),
static files like CSS/JS/images (in `frontend/static/`),
and our local JSON data helpers (in `backend/storage.py`).
"""

import os
import sys
from datetime import date
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

# Ensure project root is on sys.path for both local runs and Vercel serverless imports
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.storage import (
    authenticate_user,
    create_booking,
    get_all_photographers,
    get_bookings_for_email,
    get_gallery_items,
    get_photographer_by_id,
    register_user,
    save_contact_message,
)

# Resolve paths to the separate `frontend/templates` and `frontend/static` folders
TEMPLATE_DIR = os.path.join(BASE_DIR, "frontend", "templates")
STATIC_DIR = os.path.join(BASE_DIR, "frontend", "static")

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR,
)

# Secret key is used by Flask to sign session cookies and flash messages.
# In production on AWS EC2, set FLASK_SECRET_KEY in an environment variable.
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "capturemoments-beginner-dev-key")


@app.context_processor
def inject_global_template_vars():
    """Make current logged-in user and current year available on every page."""
    return {
        "current_user": session.get("user"),
        "current_year": date.today().year,
    }


# ---------------------------------------------------------------------------
# 1. Home Page
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    photographers = get_all_photographers()
    featured_gallery = get_gallery_items()[:4]
    return render_template(
        "index.html",
        photographers=photographers,
        featured_gallery=featured_gallery,
        active_page="home",
    )


# ---------------------------------------------------------------------------
# 2. About Us Page
# ---------------------------------------------------------------------------
@app.route("/about")
def about():
    return render_template("about.html", active_page="about")


# ---------------------------------------------------------------------------
# 3. Photographer Gallery Page
# ---------------------------------------------------------------------------
@app.route("/gallery")
def gallery():
    selected_category = request.args.get("category", "all").lower()
    items = get_gallery_items(selected_category)
    categories = ["all", "events", "portraits", "lifestyle", "travel"]
    return render_template(
        "gallery.html",
        gallery_items=items,
        categories=categories,
        selected_category=selected_category,
        active_page="gallery",
    )


# ---------------------------------------------------------------------------
# 4. Photographer Profiles Page
# ---------------------------------------------------------------------------
@app.route("/photographers")
def photographers():
    all_photographers = get_all_photographers()
    return render_template(
        "photographers.html",
        photographers=all_photographers,
        active_page="photographers",
    )


# ---------------------------------------------------------------------------
# 5. Booking Form Page
# ---------------------------------------------------------------------------
@app.route("/booking", methods=["GET", "POST"])
def booking():
    all_photographers = get_all_photographers()
    preselected_photographer = request.args.get("photographer", "")

    if request.method == "POST":
        client_name = request.form.get("client_name", "")
        client_email = request.form.get("client_email", "")
        client_phone = request.form.get("client_phone", "")
        photographer_id = request.form.get("photographer_id", "")
        event_type = request.form.get("event_type", "")
        event_date = request.form.get("event_date", "")
        duration_hours = request.form.get("duration_hours", "2")
        location = request.form.get("location", "")
        notes = request.form.get("notes", "")

        # Basic beginner-friendly validation
        if not all([client_name.strip(), client_email.strip(), photographer_id, event_type, event_date, location.strip()]):
            flash("Please fill in all required booking fields.", "error")
        else:
            success, message, new_booking = create_booking(
                client_name=client_name,
                client_email=client_email,
                client_phone=client_phone,
                photographer_id=photographer_id,
                event_type=event_type,
                event_date=event_date,
                duration_hours=duration_hours,
                location=location,
                notes=notes,
            )
            if success:
                flash(message, "success")
                # Store the last booking in session so we can display a confirmation summary
                session["last_booking"] = new_booking
                return redirect(url_for("booking"))
            flash(message, "error")

    user_bookings = []
    if session.get("user"):
        user_bookings = get_bookings_for_email(session["user"]["email"])

    last_booking = session.pop("last_booking", None)
    return render_template(
        "booking.html",
        photographers=all_photographers,
        preselected_photographer=preselected_photographer,
        user_bookings=user_bookings,
        last_booking=last_booking,
        min_date=date.today().isoformat(),
        active_page="booking",
    )


# ---------------------------------------------------------------------------
# 6. Login & Registration Page
# ---------------------------------------------------------------------------
@app.route("/auth", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
@app.route("/register", methods=["GET", "POST"])
def auth():
    # Default active tab ('login' or 'register') based on URL or query parameter
    default_tab = "register" if request.path == "/register" or request.args.get("tab") == "register" else "login"

    if request.method == "POST":
        action = request.form.get("action", "login")

        if action == "register":
            default_tab = "register"
            full_name = request.form.get("full_name", "")
            email = request.form.get("email", "")
            phone = request.form.get("phone", "")
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            if not all([full_name.strip(), email.strip(), password]):
                flash("Full name, email, and password are required.", "error")
            elif len(password) < 6:
                flash("Password must be at least 6 characters long.", "error")
            elif password != confirm_password:
                flash("Passwords do not match. Please try again.", "error")
            else:
                success, message, user = register_user(full_name, email, password, phone)
                if success:
                    session["user"] = {
                        "id": user["id"],
                        "full_name": user["full_name"],
                        "email": user["email"],
                        "phone": user["phone"],
                    }
                    flash(message, "success")
                    return redirect(url_for("booking"))
                flash(message, "error")

        elif action == "login":
            default_tab = "login"
            email = request.form.get("email", "")
            password = request.form.get("password", "")

            if not email.strip() or not password:
                flash("Please enter both your email and password.", "error")
            else:
                success, message, user = authenticate_user(email, password)
                if success:
                    session["user"] = {
                        "id": user["id"],
                        "full_name": user["full_name"],
                        "email": user["email"],
                        "phone": user["phone"],
                    }
                    flash(message, "success")
                    return redirect(url_for("home"))
                flash(message, "error")

    return render_template("auth.html", active_tab=default_tab, active_page="auth")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been signed out.", "info")
    return redirect(url_for("home"))


# ---------------------------------------------------------------------------
# 7. Contact Us Page
# ---------------------------------------------------------------------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        subject = request.form.get("subject", "")
        message = request.form.get("message", "")

        if not all([name.strip(), email.strip(), subject.strip(), message.strip()]):
            flash("Please complete all fields before sending your message.", "error")
        else:
            entry = save_contact_message(name, email, subject, message)
            flash(
                f"Thank you, {entry['name']}! Your message ({entry['id']}) has been received. We will reply shortly.",
                "success",
            )
            return redirect(url_for("contact"))

    return render_template("contact.html", active_page="contact")


# ---------------------------------------------------------------------------
# Simple JSON Endpoints (Helpful for frontend checks & health monitoring)
# ---------------------------------------------------------------------------
@app.route("/api/photographers")
def api_photographers():
    return jsonify(get_all_photographers())


@app.route("/api/photographers/<photographer_id>")
def api_photographer_detail(photographer_id):
    photographer = get_photographer_by_id(photographer_id)
    if not photographer:
        return jsonify({"error": "Photographer not found"}), 404
    return jsonify(photographer)


@app.route("/health")
def health():
    return jsonify({"status": "healthy", "service": "CaptureMoments"})


if __name__ == "__main__":
    # Run the development server on 0.0.0.0:5000 for local Wi-Fi testing
    app.run(host="0.0.0.0", port=5000, debug=True)
