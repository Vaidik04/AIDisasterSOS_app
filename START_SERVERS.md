# How to View SOS Messages

## Step 1: Start Backend Server

Open a terminal and run:
```bash
cd D:\Python\Projects\Hackathon\backend
python app.py
```

The backend will run on: `http://localhost:5000`

## Step 2: Start Dashboard (React App)

Open another terminal and run:
```bash
cd D:\Python\Projects\Hackathon\dashboard
npm install  # First time only
npm start
```

The dashboard will open at: `http://localhost:3000`

## Step 3: View Messages

1. Open your browser and go to: `http://localhost:3000`
2. You'll see:
   - **Real-time Alerts** section showing all SOS messages
   - **GPS Heatmap** showing message locations on a map
   - **Statistics** showing total, high priority, pending, and rescued counts

## Step 4: Test API Directly

You can also check messages via API:
```bash
# Get all SOS messages
curl http://localhost:5000/api/sos/list

# Get heatmap data
curl http://localhost:5000/api/heatmap/data
```

## Current Messages in Database

You have 2 messages stored:
1. "hello hello" - Priority: 10% - Status: pending
2. "hi" - Priority: 27.5% - Status: pending

