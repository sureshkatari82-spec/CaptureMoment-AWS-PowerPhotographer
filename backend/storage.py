"""
storage.py - Simple local JSON file storage for CaptureMoments.

Beginner Note:
We store users, bookings, and contact messages in local JSON files inside the
`data/` folder so your data is saved even if you restart the server.
In future lessons, we will replace these functions with AWS DynamoDB and AWS SNS!
"""

import json
import os
import uuid
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# Locate the project root and `data/` directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_DATA_DIR = os.path.join(BASE_DIR, "data")


def _resolve_data_dir():
    """
    Use `data/` locally, or `/tmp/capturemoments_data` on read-only serverless
    environments like Vercel where the deployment directory cannot be written to.
    """
    if os.environ.get("VERCEL"):
        return os.path.join("/tmp", "capturemoments_data")
    if os.path.exists(REPO_DATA_DIR):
        if os.access(REPO_DATA_DIR, os.W_OK):
            return REPO_DATA_DIR
        return os.path.join("/tmp", "capturemoments_data")
    if os.access(BASE_DIR, os.W_OK):
        return REPO_DATA_DIR
    return os.path.join("/tmp", "capturemoments_data")


DATA_DIR = _resolve_data_dir()

USERS_FILE = os.path.join(DATA_DIR, "users.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")
CONTACTS_FILE = os.path.join(DATA_DIR, "contacts.json")

# Sample photographer profiles (later stored in DynamoDB)
PHOTOGRAPHERS = [
    {
        "id": "elena-vance",
        "name": "Elena Vance",
        "title": "Wedding & Lifestyle Photographer",
        "location": "San Francisco, CA",
        "experience": "8 Years",
        "hourly_rate": 180,
        "rating": 4.9,
        "reviews_count": 124,
        "specialty": "Weddings, Engagements & Golden-Hour Portraits",
        "gear": "Sony Alpha A7R V • 50mm f/1.2 GM • 85mm f/1.4",
        "image": "images/photographer-1.jpg",
        "bio": (
            "Elena specializes in candid, sun-drenched storytelling. She captures "
            "genuine emotion and timeless moments for couples and families without "
            "stiff posing."
        ),
        "packages": ["Wedding Day Coverage", "Engagement Session", "Family Lifestyle"],
    },
    {
        "id": "marcus-thorne",
        "name": "Marcus Thorne",
        "title": "Studio Portrait & Commercial Photographer",
        "location": "New York, NY",
        "experience": "10 Years",
        "hourly_rate": 210,
        "rating": 4.9,
        "reviews_count": 98,
        "specialty": "Editorial Portraits, Headshots & Brand Campaigns",
        "gear": "Canon EOS R5 • Profoto B10X Studio Lighting • 24-70mm f/2.8",
        "image": "images/photographer-2.jpg",
        "bio": (
            "With a decade of editorial and studio lighting expertise, Marcus "
            "crafts crisp, magazine-quality portraits for executives, artists, "
            "and modern brands."
        ),
        "packages": ["Executive Headshots", "Creative Editorial", "Brand Lookbook"],
    },
    {
        "id": "priya-nair",
        "name": "Priya Nair",
        "title": "Events, Travel & Nature Photographer",
        "location": "Seattle, WA",
        "experience": "6 Years",
        "hourly_rate": 160,
        "rating": 4.8,
        "reviews_count": 86,
        "specialty": "Corporate Galas, Cultural Events & Fine-Art Landscapes",
        "gear": "Nikon Z8 • 14-24mm f/2.8 • 70-200mm f/2.8 S",
        "image": "images/photographer-3.jpg",
        "bio": (
            "Priya blends documentary energy with fine-art composition. From "
            "bustling evening galas to misty mountain sunrises, she brings calm "
            "precision to every shoot."
        ),
        "packages": ["Corporate Event", "Cultural Celebration", "Outdoor Adventure"],
    },
]

# Sample gallery photographs displayed on the Gallery & Home pages
GALLERY_ITEMS = [
    {
        "id": "gal-1",
        "title": "Evening Gala & Champagne Toast",
        "category": "events",
        "photographer": "Priya Nair",
        "location": "Grand Ballroom, Seattle",
        "image": "images/gallery-event.jpg",
        "description": "Warm chandelier bokeh and candid celebration during an upscale evening gala.",
    },
    {
        "id": "gal-2",
        "title": "Rembrandt Studio Study",
        "category": "portraits",
        "photographer": "Marcus Thorne",
        "location": "SoHo Studio, NY",
        "image": "images/gallery-portrait.jpg",
        "description": "Directional studio portrait balancing soft shadow and crisp expression.",
    },
    {
        "id": "gal-3",
        "title": "Daylight Garden Session",
        "category": "lifestyle",
        "photographer": "Elena Vance",
        "location": "Napa Valley, CA",
        "image": "images/photographer-1.jpg",
        "description": "Natural daylight portraiture captured with a fast 50mm prime lens.",
    },
    {
        "id": "gal-4",
        "title": "Dusk Skyline Documentary",
        "category": "travel",
        "photographer": "Priya Nair",
        "location": "Downtown Terrace, WA",
        "image": "images/photographer-3.jpg",
        "description": "Golden-hour documentary storytelling framed against a twilight city horizon.",
    },
    {
        "id": "gal-5",
        "title": "Behind the Softbox",
        "category": "portraits",
        "photographer": "Marcus Thorne",
        "location": "Manhattan Studio, NY",
        "image": "images/photographer-2.jpg",
        "description": "Commercial studio lighting setup tailored for crisp editorial portraits.",
    },
]


def _ensure_data_dir():
    """Create the local data folder if it does not exist yet."""
    os.makedirs(DATA_DIR, exist_ok=True)


def _read_json(filepath, default=None):
    """Read a JSON file safely, falling back to repo seed data if using /tmp."""
    _ensure_data_dir()
    target_path = filepath
    if not os.path.exists(target_path):
        seed_path = os.path.join(REPO_DATA_DIR, os.path.basename(filepath))
        if target_path != seed_path and os.path.exists(seed_path):
            target_path = seed_path
        else:
            return [] if default is None else default
    try:
        with open(target_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return [] if default is None else default


def _write_json(filepath, data):
    """Write Python data (list or dict) to a formatted JSON file."""
    _ensure_data_dir()
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


# ---------------------------------------------------------------------------
# Photographers & Gallery Helpers
# ---------------------------------------------------------------------------

def get_all_photographers():
    """Return the list of all available photographers."""
    return PHOTOGRAPHERS


def get_photographer_by_id(photographer_id):
    """Find a single photographer dictionary by ID, or return None."""
    for photographer in PHOTOGRAPHERS:
        if photographer["id"] == photographer_id:
            return photographer
    return None


def get_gallery_items(category=None):
    """Return gallery photos, optionally filtered by category."""
    if not category or category.lower() == "all":
        return GALLERY_ITEMS
    return [item for item in GALLERY_ITEMS if item["category"] == category.lower()]


# ---------------------------------------------------------------------------
# User Authentication Helpers
# ---------------------------------------------------------------------------

def register_user(full_name, email, password, phone=""):
    """
    Create a new user account and save it to `users.json`.
    Returns (success: bool, message: str, user_dict_or_none).
    """
    users = _read_json(USERS_FILE, [])
    normalized_email = email.strip().lower()

    # Check if an account already exists with this email
    for existing in users:
        if existing["email"] == normalized_email:
            return False, "An account with this email already exists.", None

    new_user = {
        "id": f"USR-{uuid.uuid4().hex[:8].upper()}",
        "full_name": full_name.strip(),
        "email": normalized_email,
        "phone": phone.strip(),
        "password_hash": generate_password_hash(password, method="pbkdf2:sha256"),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    users.append(new_user)
    _write_json(USERS_FILE, users)
    return True, "Account created successfully! Welcome to CaptureMoments.", new_user


def authenticate_user(email, password):
    """
    Verify email and password against `users.json`.
    Returns (success: bool, message: str, user_dict_or_none).
    """
    users = _read_json(USERS_FILE, [])
    normalized_email = email.strip().lower()

    for user in users:
        if user["email"] == normalized_email:
            if check_password_hash(user["password_hash"], password):
                return True, f"Welcome back, {user['full_name']}!", user
            return False, "Incorrect password. Please try again.", None

    return False, "No account found with that email address.", None


# ---------------------------------------------------------------------------
# Booking Helpers
# ---------------------------------------------------------------------------

def create_booking(
    client_name,
    client_email,
    client_phone,
    photographer_id,
    event_type,
    event_date,
    duration_hours,
    location,
    notes="",
):
    """
    Validate and save a photography session booking to `bookings.json`.
    Returns (success: bool, message: str, booking_or_none).
    """
    photographer = get_photographer_by_id(photographer_id)
    if not photographer:
        return False, "Please select a valid photographer.", None

    try:
        hours = max(1, min(12, int(duration_hours)))
    except (TypeError, ValueError):
        hours = 2

    estimated_total = hours * photographer["hourly_rate"]

    booking = {
        "booking_id": f"CM-{uuid.uuid4().hex[:6].upper()}",
        "client_name": client_name.strip(),
        "client_email": client_email.strip().lower(),
        "client_phone": client_phone.strip(),
        "photographer_id": photographer["id"],
        "photographer_name": photographer["name"],
        "hourly_rate": photographer["hourly_rate"],
        "event_type": event_type.strip(),
        "event_date": event_date.strip(),
        "duration_hours": hours,
        "estimated_total": estimated_total,
        "location": location.strip(),
        "notes": notes.strip(),
        "status": "Confirmed (Local)",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    bookings = _read_json(BOOKINGS_FILE, [])
    bookings.insert(0, booking)  # Newest first
    _write_json(BOOKINGS_FILE, bookings)
    return True, f"Booking {booking['booking_id']} confirmed with {photographer['name']}!", booking


def get_bookings_for_email(email):
    """Return all bookings made by a specific email address."""
    if not email:
        return []
    bookings = _read_json(BOOKINGS_FILE, [])
    normalized = email.strip().lower()
    return [b for b in bookings if b.get("client_email") == normalized]


# ---------------------------------------------------------------------------
# Contact Message Helpers
# ---------------------------------------------------------------------------

def save_contact_message(name, email, subject, message):
    """Save a Contact Us inquiry to `contacts.json`."""
    contacts = _read_json(CONTACTS_FILE, [])
    entry = {
        "id": f"MSG-{uuid.uuid4().hex[:6].upper()}",
        "name": name.strip(),
        "email": email.strip().lower(),
        "subject": subject.strip(),
        "message": message.strip(),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    contacts.insert(0, entry)
    _write_json(CONTACTS_FILE, contacts)
    return entry
