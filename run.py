"""
run.py - Beginner-friendly entry point to start the CaptureMoments Flask app.

Usage:
    python3 run.py
"""

from backend.app import app

if __name__ == "__main__":
    print("Starting CaptureMoments on http://0.0.0.0:5000 (accessible on your local Wi-Fi)")
    app.run(host="0.0.0.0", port=5000, debug=True)
