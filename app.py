
import os
import re
import hmac
import secrets
import sqlite3
import smtplib
import logging

from datetime import datetime, timezone
from email.message import EmailMessage

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)


# ==========================================
# 1. FLASK CONFIGURATION
# ==========================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "development-only-change-this-secret-key"
)

app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

app.logger.setLevel(logging.INFO)


# ==========================================
# 2. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

os.makedirs(INSTANCE_DIR, exist_ok=True)

DATABASE = os.path.join(
    INSTANCE_DIR,
    "contact_messages.db"
)


def get_db_connection():

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS messages (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT NOT NULL,

            message TEXT NOT NULL,

            created_at TEXT NOT NULL

        )
    """)

    connection.commit()

    connection.close()

    app.logger.info("Database initialized successfully.")


# ==========================================
# 3. EMAIL NOTIFICATION
# ==========================================

def send_email_notification(name, sender_email, message):

    smtp_host = os.environ.get(
        "SMTP_HOST",
        "smtp.gmail.com"
    )

    smtp_port = int(
        os.environ.get("SMTP_PORT", "465")
    )

    smtp_username = os.environ.get("SMTP_USERNAME")

    smtp_password = os.environ.get("SMTP_APP_PASSWORD")

    receiver_email = os.environ.get("CONTACT_RECEIVER")

    if not all([
        smtp_username,
        smtp_password,
        receiver_email
    ]):

        app.logger.warning(
            "Email not sent: SMTP environment variables are missing."
        )

        return False

    email_message = EmailMessage()

    email_message["Subject"] = "New Portfolio Contact Message"

    email_message["From"] = smtp_username

    email_message["To"] = receiver_email

    email_message["Reply-To"] = sender_email

    email_message.set_content(
        f"""
You have received a new message from your portfolio website.

Name: {name}

Email: {sender_email}

Message:

{message}
"""
    )

    try:

        if smtp_port == 465:

            with smtplib.SMTP_SSL(
                smtp_host,
                smtp_port,
                timeout=20
            ) as server:

                server.login(
                    smtp_username,
                    smtp_password
                )

                server.send_message(email_message)

        else:

            with smtplib.SMTP(
                smtp_host,
                smtp_port,
                timeout=20
            ) as server:

                server.ehlo()

                server.starttls()

                server.ehlo()

                server.login(
                    smtp_username,
                    smtp_password
                )

                server.send_message(email_message)

        app.logger.info(
            "Email notification sent successfully."
        )

        return True

    except Exception:

        app.logger.exception(
            "Email notification failed."
        )

        return False


# ==========================================
# 4. HOME PAGE
# ==========================================

@app.route("/")
def home():

    session["csrf_token"] = secrets.token_urlsafe(32)

    return render_template(
        "index.html",
        csrf_token=session["csrf_token"]
    )


# ==========================================
# 5. CONTACT FORM
# ==========================================

@app.route("/contact", methods=["POST"])
def contact():

    app.logger.info("Contact form submission received.")

    # --------------------------------------
    # CSRF PROTECTION
    # --------------------------------------

    submitted_token = request.form.get(
        "csrf_token",
        ""
    )

    saved_token = session.get("csrf_token", "")

    if not saved_token or not hmac.compare_digest(
        submitted_token,
        saved_token
    ):

        app.logger.warning(
            "Contact form rejected: CSRF validation failed."
        )

        flash(
            "Your session expired. Please refresh the page and try again.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    # --------------------------------------
    # HONEYPOT SPAM PROTECTION
    # --------------------------------------

    website_field = request.form.get(
        "extra_field",
        ""
    ).strip()

    if website_field:

        app.logger.warning(
            "Contact form rejected by honeypot."
        )

        return redirect(url_for("home") + "#contact")


    # --------------------------------------
    # GET FORM DATA
    # --------------------------------------

    name = request.form.get(
        "name",
        ""
    ).strip()

    sender_email = request.form.get(
        "email",
        ""
    ).strip()

    message = request.form.get(
        "message",
        ""
    ).strip()


    # --------------------------------------
    # INPUT VALIDATION
    # --------------------------------------

    if not name or not sender_email or not message:

        flash(
            "Please complete all the fields.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    if len(name) > 100:

        flash(
            "Your name is too long.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    if len(sender_email) > 254:

        flash(
            "Please enter a valid email address.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    if len(message) > 5000:

        flash(
            "Your message is too long.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(email_pattern, sender_email):

        flash(
            "Please enter a valid email address.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    # --------------------------------------
    # SAVE MESSAGE TO SQLITE
    # --------------------------------------

    try:

        connection = get_db_connection()

        connection.execute(
            """
            INSERT INTO messages
            (name, email, message, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                sender_email,
                message,
                datetime.now(timezone.utc).isoformat()
            )
        )

        connection.commit()

        connection.close()

        app.logger.info(
            "Contact message saved to database."
        )

    except sqlite3.Error:

        app.logger.exception(
            "Database error while saving contact message."
        )

        flash(
            "Something went wrong while saving your message. Please try again.",
            "error"
        )

        return redirect(url_for("home") + "#contact")


    # --------------------------------------
    # SEND EMAIL NOTIFICATION
    # --------------------------------------

    email_sent = send_email_notification(
        name,
        sender_email,
        message
    )


    # --------------------------------------
    # USER FEEDBACK
    # --------------------------------------

    if email_sent:

        flash(
            "Your message has been sent successfully! Thank you for reaching out.",
            "success"
        )

    else:

        flash(
            "Your message was saved successfully, but the email notification could not be sent.",
            "warning"
        )


    # --------------------------------------
    # REFRESH CSRF TOKEN
    # --------------------------------------

    session.pop("csrf_token", None)

    return redirect(url_for("home") + "#contact")


# ==========================================
# 6. ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return "Page not found.", 404


@app.errorhandler(413)
def request_too_large(error):

    return "The submitted request is too large.", 413


# ==========================================
# 7. START APPLICATION
# ==========================================


# Initialize database when the application starts
initialize_database()


# Run locally when app.py is executed directly
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )

