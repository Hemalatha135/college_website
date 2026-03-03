# College Website - Frontend & Backend Connection Setup

## Summary of Changes

Your college website frontend and backend have been successfully connected! Here's what was done:

### 1. **Backend API Setup** (App.py)
The Flask backend already had all the required API endpoints configured:
- `POST /api/inquiry` - Submit student inquiry form
- `GET /api/announcements` - Retrieve news/updates
- `POST /api/announcements` - Add new announcements
- `GET /api/stats` - Get college statistics
- `GET /api/health` - Health check endpoint
- `GET /` - Serves the website HTML

### 2. **Frontend Update** (index.html)
Updated the JavaScript form submission to connect with the backend:

#### What Changed:
- **Before**: Form data was only validated and displayed locally
- **After**: Form data is now sent to the backend API via HTTP POST request

#### Key Updates:
```javascript
// Now uses async fetch() to send data to /api/inquiry
fetch('/api/inquiry', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData)
})
```

### 3. **Course Options Fixed**
Updated course dropdown to match backend validation:
- BE - Mechanical Engineering
- BE - Electronics & Communication Engineering
- BE - Electrical & Electronics Engineering
- BE - Computer Science Engineering
- B.Tech - Information Technology
- B.Tech - Artificial Intelligence & Data Science

---

## How to Run the Project

### Step 1: Install Dependencies
```bash
pip install -r Requirements.txt
```

Required packages:
- flask==3.0.0
- flask-cors==4.0.0
- flask-mail==0.10.0

### Step 2: Start the Backend Server
```bash
cd d:\projects\clg_web
python App.py
```

You should see:
```
============================================================
  🎓 P.T.Lee CNCET - Backend Server
============================================================
  Server running at: http://localhost:5000
  ✅ Database initialized successfully.
```

### Step 3: Open the Website
Open your browser and navigate to:
```
http://localhost:5000
```

---

## Testing the Connection

### Run the Test Script
```bash
python test_api.py
```

This tests:
- ✅ Health check
- ✅ Statistics API
- ✅ Announcements retrieval
- ✅ Inquiry form submission

### Manual Testing
1. Scroll to the "Send an Inquiry" section
2. Fill in all fields (Name, Email, Phone, Course, Message)
3. Click "Submit Inquiry"
4. You should see a success message and the form should clear

The inquiry data is now saved to the SQLite database and available in the admin panel.

---

## How the Connection Works

### Request Flow:
```
User fills form in Browser (index.html)
         ↓
JavaScript calls: fetch('/api/inquiry', {POST request})
         ↓
Form data sent to Flask backend (App.py)
         ↓
Flask validates the data using VALID_COURSES
         ↓
Data saved to SQLite database (ptleecncet.db)
         ↓
Optional: Email sent to admin [requires email config]
         ↓
Response returned to browser
         ↓
Success message displayed to user
```

---

## Admin Features

### View All Inquiries
```bash
# API endpoint
GET http://localhost:5000/api/inquiries
```

### Update Inquiry Status
```bash
# API endpoint
PUT http://localhost:5000/api/inquiries/<inquiry_id>/status

# Request body:
{
    "status": "contacted" | "admitted" | "rejected"
}
```

### Get Announcements
```bash
GET http://localhost:5000/api/announcements
```

### Add New Announcement
```bash
POST http://localhost:5000/api/announcements
{
    "title": "Title here",
    "content": "Content here"
}
```

---

## Database Information

### Database File
`ptleecncet.db` (SQLite database)

### Tables Created:
1. **inquiries** - Student inquiry submissions
2. **visitors** - Visitor logs
3. **announcements** - News and updates

### Inquiry Record Example:
```
id       - Auto-incremented inquiry ID
name     - Student name
email    - Student email
phone    - 10-digit Indian mobile number
course   - Selected course from VALID_COURSES
message  - Additional message
status   - pending, contacted, admitted, rejected
created_at - Timestamp
```

---

## Email Configuration (Optional)

To enable confirmation emails, update `App.py` with your email credentials:

```python
app.config['MAIL_SERVER']   = 'smtp.gmail.com'
app.config['MAIL_PORT']     = 587
app.config['MAIL_USE_TLS']  = True
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'        # ← Update
app.config['MAIL_PASSWORD'] = 'your_app_password'           # ← Update
app.config['MAIL_DEFAULT_SENDER'] = 'your_email@gmail.com'  # ← Update
```

For Gmail:
1. Enable 2-factor authentication
2. Generate an "App Password" (not your regular password)
3. Use the app password in the config

---

## File Structure

```
d:\projects\clg_web\
├── App.py              # Flask backend server
├── index.html          # Website frontend
├── Requirements.txt    # Python dependencies
├── ptleecncet.db      # SQLite database (auto-created)
├── test_api.py        # API testing script
├── images/            # Static images folder
└── README.md          # Documentation
```

---

## Success Indicators

✅ Backend status: Running on port 5000
✅ Database: Initialized with example announcement
✅ Frontend: Serving on `/` route
✅ CORS: Enabled for all origins
✅ Form validation: Working on both frontend & backend

---

## Troubleshooting

### Issue: "API not responding" error
**Solution**: 
- Make sure Flask server is running: `python App.py`
- Check if it's on http://localhost:5000
- Check firewall settings

### Issue: "Invalid course selection"
**Solution**: Ensure selected course matches VALID_COURSES list in App.py

### Issue: "Phone number validation failed"
**Solution**: Must be 10-digit Indian mobile number (starting with 6-9)

### Issue: Email not sending
**Solution**: 
- Email config may need update
- Check `app.config['MAIL_USERNAME']` and `MAIL_PASSWORD`
- Not critical for form submission to work

---

## Next Steps

1. **Customize**: Update college name, courses, and contact info as needed
2. **Deploy**: Move from Flask development server to production WSGI server
3. **Add admin panel**: Create dashboard to manage inquiries
4. **Enable emails**: Configure SMTP for confirmation emails
5. **Database backup**: Regular backups of ptleecncet.db

---

**Connection Status**: ✅ CONNECTED AND WORKING

Your frontend and backend are now fully connected and operational!
