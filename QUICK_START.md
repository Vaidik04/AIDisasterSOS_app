# 🚨 Quick Start Guide - View SOS Messages

## ✅ Your Messages ARE Being Stored!

You have **2 messages** already in the database. Here's how to see them:

---

## Option 1: Simple HTML Viewer (Easiest)

1. **Start the backend:**
   ```bash
   cd D:\Python\Projects\Hackathon\backend
   python app.py
   ```

2. **Open the HTML file:**
   - Double-click: `backend/view_messages.html`
   - Or open in browser: `file:///D:/Python/Projects/Hackathon/backend/view_messages.html`

3. **You'll see:**
   - All SOS messages
   - Statistics (total, high priority, pending, rescued)
   - Auto-refreshes every 5 seconds

---

## Option 2: React Dashboard (Full Features)

1. **Start the backend:**
   ```bash
   cd D:\Python\Projects\Hackathon\backend
   python app.py
   ```

2. **Install dashboard dependencies (first time only):**
   ```bash
   cd D:\Python\Projects\Hackathon\dashboard
   npm install
   ```

3. **Start the dashboard:**
   ```bash
   npm start
   ```

4. **Open browser:**
   - Go to: `http://localhost:3000`
   - You'll see:
     - Real-time alerts
     - GPS heatmap with markers
     - Full statistics
     - Interactive map

---

## Option 3: Check Database Directly

```bash
cd D:\Python\Projects\Hackathon\backend
sqlite3 disaster_response.db "SELECT id, message, priority_score, status FROM sos_messages;"
```

---

## Option 4: Test API Directly

With backend running, test in browser or terminal:

```bash
# Get all messages
curl http://localhost:5000/api/sos/list

# Or open in browser:
http://localhost:5000/api/sos/list
```

---

## Current Messages in Your Database:

1. **"hello hello"**
   - Priority: 10%
   - Status: pending
   - Location: 37.4220, -122.0840

2. **"hi"**
   - Priority: 27.5%
   - Status: pending
   - Location: 37.4220, -122.0840

---

## Troubleshooting

**If you see "Connection refused" or errors:**
- Make sure backend is running: `python app.py`
- Check it's on port 5000
- Verify no firewall blocking

**If dashboard doesn't load:**
- Make sure you ran `npm install` first
- Check for errors in terminal
- Try clearing browser cache

---

## Summary

✅ Messages ARE being saved to database  
✅ Backend API is working  
✅ You just need to VIEW them using one of the options above!

**Recommended:** Use Option 1 (HTML viewer) - it's the simplest!

