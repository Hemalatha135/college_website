"""
P.T.Lee CNCET - College Website Backend
Flask Python Backend
Requirements: pip install flask flask-cors flask-mail sqlite3
"""

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from flask_mail import Mail, Message
import sqlite3
import os
import re
import logging
from datetime import datetime

# ─────────────────────────────────────────
#  App Configuration
# ─────────────────────────────────────────
app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from your HTML frontend

app.config['SECRET_KEY'] = 'ptleecncet-secret-key-2024'

# ── Email Configuration (update with real SMTP credentials) ──
app.config['MAIL_SERVER']   = 'smtp.gmail.com'
app.config['MAIL_PORT']     = 587
app.config['MAIL_USE_TLS']  = True
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'        # ← Change this
app.config['MAIL_PASSWORD'] = 'your_app_password'           # ← Change this
app.config['MAIL_DEFAULT_SENDER'] = 'your_email@gmail.com'  # ← Change this

mail = Mail(app)

# ── Logging ──
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_FILE = 'ptleecncet.db'

# ─────────────────────────────────────────
#  Database Setup
# ─────────────────────────────────────────
def get_db():
    """Get a database connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables."""
    conn = get_db()
    cursor = conn.cursor()

    # Inquiries table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inquiries (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            email       TEXT NOT NULL,
            phone       TEXT NOT NULL,
            course      TEXT NOT NULL,
            message     TEXT,
            status      TEXT DEFAULT 'pending',
            created_at  TEXT NOT NULL
        )
    ''')

    # Visitors log table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS visitors (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT,
            page       TEXT,
            visited_at TEXT NOT NULL
        )
    ''')

    # News/Announcements table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS announcements (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            content    TEXT NOT NULL,
            is_active  INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        )
    ''')

    # Insert default announcement
    cursor.execute('''
        INSERT OR IGNORE INTO announcements (id, title, content, is_active, created_at)
        VALUES (1,
            'Admissions Open 2024-25',
            'Applications are now open for all BE and B.Tech programs. Counseling Code: 1226.',
            1,
            ?)
    ''', (datetime.now().isoformat(),))

    conn.commit()
    conn.close()
    logger.info("✅ Database initialized successfully.")

# ─────────────────────────────────────────
#  Utility Functions
# ─────────────────────────────────────────
def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    pattern = r'^[6-9]\d{9}$'
    return re.match(pattern, phone) is not None

VALID_COURSES = [
    'BE - Mechanical Engineering',
    'BE - Electronics & Communication Engineering',
    'BE - Electrical & Electronics Engineering',
    'BE - Computer Science Engineering',
    'B.Tech - Information Technology',
    'B.Tech - Artificial Intelligence & Data Science',
]

# ─────────────────────────────────────────
#  Routes
# ─────────────────────────────────────────

@app.route('/')
def index():
    """Serve the main college website."""
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return jsonify({'error': 'index.html not found. Place it in the same folder as app.py'}), 404


@app.route('/api/inquiry', methods=['POST'])
def submit_inquiry():
    """
    Handle student inquiry form submission.
    Saves to DB and sends confirmation email.

    Expected JSON body:
    {
        "name":    "Student Name",
        "email":   "student@email.com",
        "phone":   "9876543210",
        "course":  "BE - Computer Science Engineering",
        "message": "I want to know about admission..."
    }
    """
    try:
        data = request.get_json()

        # ── Validation ──
        required = ['name', 'email', 'phone', 'course']
        for field in required:
            if not data.get(field, '').strip():
                return jsonify({'success': False, 'error': f'{field.capitalize()} is required.'}), 400

        name    = data['name'].strip()
        email   = data['email'].strip().lower()
        phone   = data['phone'].strip()
        course  = data['course'].strip()
        message = data.get('message', '').strip()

        if not validate_email(email):
            return jsonify({'success': False, 'error': 'Invalid email address.'}), 400

        if not validate_phone(phone):
            return jsonify({'success': False, 'error': 'Enter a valid 10-digit Indian mobile number.'}), 400

        if course not in VALID_COURSES:
            return jsonify({'success': False, 'error': 'Please select a valid course.'}), 400

        # ── Save to Database ──
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO inquiries (name, email, phone, course, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, email, phone, course, message, datetime.now().isoformat()))
        inquiry_id = cursor.lastrowid
        conn.commit()
        conn.close()

        logger.info(f"📩 New inquiry #{inquiry_id} from {name} ({email})")

        # ── Send Confirmation Email ──
        try:
            send_confirmation_email(name, email, course, inquiry_id)
            send_admin_notification(name, email, phone, course, message, inquiry_id)
        except Exception as mail_err:
            logger.warning(f"⚠️  Email failed (inquiry still saved): {mail_err}")

        return jsonify({
            'success':    True,
            'message':    f'Thank you, {name}! Your inquiry #{inquiry_id} has been received. We will contact you soon.',
            'inquiry_id': inquiry_id
        }), 201

    except Exception as e:
        logger.error(f"❌ Inquiry error: {e}")
        return jsonify({'success': False, 'error': 'Server error. Please try again.'}), 500


@app.route('/api/inquiries', methods=['GET'])
def get_inquiries():
    """
    Admin endpoint: get all inquiries.
    Usage: GET /api/inquiries?status=pending
    """
    try:
        status = request.args.get('status', '')
        conn = get_db()
        cursor = conn.cursor()

        if status:
            cursor.execute('SELECT * FROM inquiries WHERE status = ? ORDER BY created_at DESC', (status,))
        else:
            cursor.execute('SELECT * FROM inquiries ORDER BY created_at DESC')

        rows = cursor.fetchall()
        conn.close()

        inquiries = [dict(row) for row in rows]
        return jsonify({'success': True, 'count': len(inquiries), 'inquiries': inquiries})

    except Exception as e:
        logger.error(f"❌ Get inquiries error: {e}")
        return jsonify({'success': False, 'error': 'Server error.'}), 500


@app.route('/api/inquiries/<int:inquiry_id>/status', methods=['PUT'])
def update_inquiry_status(inquiry_id):
    """
    Admin endpoint: update inquiry status.
    Body: { "status": "contacted" | "admitted" | "rejected" }
    """
    try:
        data = request.get_json()
        new_status = data.get('status', '').strip()

        valid_statuses = ['pending', 'contacted', 'admitted', 'rejected']
        if new_status not in valid_statuses:
            return jsonify({'success': False, 'error': f'Status must be one of: {valid_statuses}'}), 400

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('UPDATE inquiries SET status = ? WHERE id = ?', (new_status, inquiry_id))
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({'success': False, 'error': 'Inquiry not found.'}), 404
        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': f'Inquiry #{inquiry_id} status updated to {new_status}.'})

    except Exception as e:
        logger.error(f"❌ Update status error: {e}")
        return jsonify({'success': False, 'error': 'Server error.'}), 500


@app.route('/api/announcements', methods=['GET'])
def get_announcements():
    """Get all active announcements for the website."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM announcements WHERE is_active = 1 ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()

        return jsonify({'success': True, 'announcements': [dict(r) for r in rows]})

    except Exception as e:
        logger.error(f"❌ Announcements error: {e}")
        return jsonify({'success': False, 'error': 'Server error.'}), 500


@app.route('/api/announcements', methods=['POST'])
def add_announcement():
    """
    Admin endpoint: add a new announcement.
    Body: { "title": "...", "content": "..." }
    """
    try:
        data = request.get_json()
        title   = data.get('title', '').strip()
        content = data.get('content', '').strip()

        if not title or not content:
            return jsonify({'success': False, 'error': 'Title and content are required.'}), 400

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO announcements (title, content, created_at) VALUES (?, ?, ?)',
            (title, content, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': 'Announcement added successfully.'}), 201

    except Exception as e:
        logger.error(f"❌ Add announcement error: {e}")
        return jsonify({'success': False, 'error': 'Server error.'}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Return college statistics (can be updated dynamically)."""
    return jsonify({
        'success': True,
        'stats': {
            'established':       1994,
            'students_enrolled': 1200,
            'faculty_count':     85,
            'courses_offered':   6,
            'placement_rate':    92,
            'counseling_code':   '1226'
        }
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status':   'ok',
        'college':  'P.T.Lee CNCET',
        'time':     datetime.now().isoformat()
    })


# ─────────────────────────────────────────
#  Email Helpers
# ─────────────────────────────────────────
def send_confirmation_email(name, email, course, inquiry_id):
    """Send confirmation email to the student."""
    msg = Message(
        subject=f'Inquiry Received - P.T.Lee CNCET (Ref #{inquiry_id})',
        recipients=[email]
    )
    msg.html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;background:#020c1b;color:#fff;border-radius:12px;overflow:hidden;">
        <div style="background:linear-gradient(135deg,#0d2444,#1a6fc4);padding:30px;text-align:center;">
            <h2 style="color:#f0b429;margin:0;">P.T.Lee CNCET</h2>
            <p style="margin:5px 0;font-size:12px;color:#aaa;">Counseling Code: 1226</p>
        </div>
        <div style="padding:30px;">
            <h3 style="color:#2196f3;">Dear {name},</h3>
            <p>Thank you for your inquiry! We have received your application for:</p>
            <div style="background:#0d2444;border-left:4px solid #f0b429;padding:15px;border-radius:4px;margin:20px 0;">
                <strong style="color:#f0b429;">Course:</strong> {course}<br>
                <strong style="color:#f0b429;">Reference #:</strong> {inquiry_id}
            </div>
            <p>Our admissions team will contact you within <strong>2 working days</strong>.</p>
            <hr style="border-color:#0d2444;margin:20px 0;">
            <p style="font-size:13px;color:#8ba4c0;">
                📍 Campus Vallal P.T.Lee Chengalvaraya Naicker Nagar, Oovery, Veliyur Post, Kanchipuram-631502<br>
                📞 044-29814031 | 29817272/73/74<br>
                ✉️ principal@ptleecncet.com
            </p>
        </div>
    </div>
    """
    mail.send(msg)
    logger.info(f"✅ Confirmation email sent to {email}")


def send_admin_notification(name, email, phone, course, message, inquiry_id):
    """Send notification email to college admin."""
    msg = Message(
        subject=f'New Inquiry #{inquiry_id} - {name} ({course})',
        recipients=['principal@ptleecncet.com']
    )
    msg.body = f"""
New Inquiry Received
====================
Reference #: {inquiry_id}
Name:        {name}
Email:       {email}
Phone:       {phone}
Course:      {course}
Message:     {message or 'N/A'}
Received At: {datetime.now().strftime('%d %b %Y, %I:%M %p')}

Login to admin dashboard to manage this inquiry.
    """
    mail.send(msg)


# ─────────────────────────────────────────
#  Run Server
# ─────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    print("=" * 55)
    print("  🎓 P.T.Lee CNCET - Backend Server")
    print("=" * 55)
    print("  Server running at: http://localhost:5000")
    print("  API Endpoints:")
    print("    POST /api/inquiry          → Submit inquiry form")
    print("    GET  /api/inquiries        → View all inquiries")
    print("    PUT  /api/inquiries/<id>/status → Update status")
    print("    GET  /api/announcements    → Get announcements")
    print("    POST /api/announcements    → Add announcement")
    print("    GET  /api/stats            → College statistics")
    print("    GET  /api/health           → Health check")
    print("=" * 55)
    app.run(debug=True, host='0.0.0.0', port=5000)

    