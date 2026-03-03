# P.T.Lee CNCET - Web App Setup Guide

## 📁 Folder Structure
```
College-Website/
├── app.py              ← Python Flask backend
├── index.html          ← Frontend (HTML/CSS/JS)
├── requirements.txt    ← Python dependencies
├── ptleecncet.db       ← SQLite database (auto-created)
└── images/
    ├── campus.jpg
    ├── logo.png
    └── naicker.jpg
```

---

## 🚀 How to Run

### Step 1 – Install Python (3.8 or above)
Download from: https://www.python.org/downloads/

### Step 2 – Install Required Packages
Open Command Prompt / Terminal in the project folder and run:
```bash
pip install -r requirements.txt
```

### Step 3 – (Optional) Configure Email
Open `app.py` and update these lines with your Gmail credentials:
```python
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'
app.config['MAIL_PASSWORD'] = 'your_app_password'   # Gmail App Password
```
> If you skip this step, the inquiry form still works — emails just won't be sent.

### Step 4 – Start the Server
```bash
python app.py
```

### Step 5 – Open the Website
Open your browser and visit:
```
http://localhost:5000
```

---

## 🔌 API Endpoints

| Method | Endpoint                         | Purpose                      |
|--------|----------------------------------|------------------------------|
| POST   | `/api/inquiry`                   | Submit student inquiry form  |
| GET    | `/api/inquiries`                 | View all inquiries (admin)   |
| GET    | `/api/inquiries?status=pending`  | Filter inquiries by status   |
| PUT    | `/api/inquiries/<id>/status`     | Update inquiry status        |
| GET    | `/api/announcements`             | Get active announcements     |
| POST   | `/api/announcements`             | Add new announcement         |
| GET    | `/api/stats`                     | College statistics           |
| GET    | `/api/health`                    | Server health check          |

---

## 📬 Test the Inquiry API

Using curl:
```bash
curl -X POST http://localhost:5000/api/inquiry \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Student","email":"test@gmail.com","phone":"9876543210","course":"BE - Computer Science Engineering","message":"Interested in admission"}'
```

---

## 🛡️ Features
- SQLite database (no extra setup needed)
- Form validation (name, email, phone, course)
- Email confirmation to student
- Email notification to college admin
- CORS enabled (frontend can talk to backend)
- All inquiries saved even if email fails
