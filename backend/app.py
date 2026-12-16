
import os
import hmac

from pathlib import Path
from functools import wraps

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from dotenv import load_dotenv

from database import init_db, save_message, get_messages, delete_message


# Load environment variables

load_dotenv(Path(__file__).with_name(".env"))

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
SECRET_KEY = os.getenv("SECRET_KEY")

if not ADMIN_USERNAME or not ADMIN_PASSWORD or not SECRET_KEY:
    raise RuntimeError("Admin credentials or SECRET_KEY missing in backend/.env")


# Flask Application

app = Flask(__name__)

app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

CORS(
    app,
    supports_credentials=True,
    origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ]
)

init_db()


# Admin Authentication

def admin_required(function):

    @wraps(function)
    def decorated_function(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return jsonify({
                "error": "Please login first"
            }), 401

        return function(*args, **kwargs)

    return decorated_function


# Home Route

@app.route("/")
def home():

    return jsonify({
        "message": "Muhammad Ali Portfolio Backend is Running!",
        "status": "Success"
    })


# Contact Form API

@app.route("/api/contact", methods=["POST"])
def contact():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "error": "Invalid request"
        }), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    message = data.get("message", "").strip()

    if not name or not email or not message:
        return jsonify({
            "error": "All fields are required"
        }), 400

    try:

        save_message(name, email, message)

        return jsonify({
            "message": "Your message has been saved successfully!"
        }), 201

    except Exception:

        app.logger.exception("Unable to save contact message")

        return jsonify({
            "error": "Unable to save your message"
        }), 500


# Admin Login API

@app.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    password = data.get("password", "")

    username_valid = (
        isinstance(username, str)
        and hmac.compare_digest(username, ADMIN_USERNAME)
    )

    password_valid = (
        isinstance(password, str)
        and hmac.compare_digest(password, ADMIN_PASSWORD)
    )

    if username_valid and password_valid:

        session.clear()
        session["admin_logged_in"] = True

        return jsonify({
            "message": "Login successful!"
        }), 200

    return jsonify({
        "error": "Invalid username or password"
    }), 401


# Admin Session Check

@app.route("/api/admin/session", methods=["GET"])
@admin_required
def admin_session():

    return jsonify({
        "logged_in": True,
        "message": "Admin is authenticated"
    })


# View Contact Messages

@app.route("/api/admin/messages", methods=["GET"])
@admin_required
def admin_messages():

    try:

        messages = get_messages()

        return jsonify({
            "total": len(messages),
            "messages": messages
        }), 200

    except Exception:

        app.logger.exception("Unable to retrieve messages")

        return jsonify({
            "error": "Unable to retrieve messages"
        }), 500


# Delete Contact Message API

@app.route("/api/admin/messages/<int:message_id>", methods=["DELETE"])
@admin_required
def admin_delete_message(message_id):

    try:

        deleted = delete_message(message_id)

        if not deleted:
            return jsonify({
                "error": "Message not found"
            }), 404

        return jsonify({
            "message": "Contact message deleted successfully!"
        }), 200

    except Exception:

        app.logger.exception("Unable to delete contact message")

        return jsonify({
            "error": "Unable to delete message"
        }), 500


# Admin Logout API

@app.route("/api/admin/logout", methods=["POST"])
@admin_required
def admin_logout():

    session.clear()

    return jsonify({
        "message": "Logged out successfully"
    }), 200


# Run Application

if __name__ == "__main__":
    app.run(debug=True, port=5000)
