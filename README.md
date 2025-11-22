# 🚨 AI-Powered Disaster Response & SOS Communication System

A comprehensive disaster response platform that helps people trapped in disasters get rescued faster using AI, mesh networking, and real-time coordination.

## Features

- 📍 **Offline-to-online messaging** using mesh networking (Bluetooth/Wi-Fi Direct)
- 🧠 **AI-based distress detection** from text/voice (NLP sentiment detection)
- 📍 **GPS heatmap dashboard** for rescue teams
- 🗣 **Voice detection** of help-keywords like "help", "bacchao", "fire", "earthquake"
- 🎥 **ML model** detecting humans in uploaded photos/videos (YOLOv8)
- ⚠ **Real-time alerts** & priority scoring system

## Tech Stack

- **Backend**: Python + Flask + YOLOv8 + NLP
- **Mobile App**: Flutter
- **Dashboard**: React + Leaflet
- **Database**: SQLite
- **Communication**: WebSockets (Socket.IO) + Wi-Fi Direct (Nearby API)

## Project Structure

```
Projects/Hackathon/
├── backend/           # Flask API with AI endpoints
│   ├── app.py
│   └── requirements.txt
├── mobile_app/        # Flutter mobile app
│   ├── lib/
│   └── pubspec.yaml
├── dashboard/         # React dashboard
│   ├── src/
│   └── package.json
└── README.md
```

## Setup Instructions

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Backend runs on `http://localhost:5000`

**Note**: For production YOLOv8 human detection:
```python
# In app.py, uncomment and configure:
from ultralytics import YOLO
model = YOLO('yolov8n.pt')  # Download model first
```

### 2. Mobile App Setup

```bash
cd mobile_app
flutter pub get
flutter run
```

**Configuration**:
- Update API URL in `lib/src/services/sos_service.dart` if needed
- For Android: Add permissions in `android/app/src/main/AndroidManifest.xml`:
  ```xml
  <uses-permission android:name="android.permission.INTERNET"/>
  <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
  <uses-permission android:name="android.permission.RECORD_AUDIO"/>
  <uses-permission android:name="android.permission.CAMERA"/>
  <uses-permission android:name="android.permission.BLUETOOTH"/>
  <uses-permission android:name="android.permission.BLUETOOTH_ADMIN"/>
  ```

### 3. Dashboard Setup

```bash
cd dashboard
npm install
npm start
```

Dashboard runs on `http://localhost:3000`

## API Endpoints

- `POST /api/sos/send` - Send SOS message with optional media
- `GET /api/sos/list` - Get all SOS messages (filter by status/priority)
- `GET /api/heatmap/data` - Get GPS heatmap data
- `POST /api/sos/<id>/update-status` - Update SOS status (pending/assigned/rescued)
- `GET/POST /api/rescue/teams` - Manage rescue teams

## How It Works

1. **User sends SOS** via mobile app:
   - Types message or uses voice input
   - Optionally adds photo/video
   - GPS location automatically captured

2. **AI Processing**:
   - NLP analyzes text for distress keywords and sentiment
   - Voice is transcribed and analyzed for help keywords
   - YOLOv8 detects humans in images/videos
   - Priority score calculated (0-1)

3. **Real-time Dashboard**:
   - GPS heatmap shows all SOS locations
   - Alerts sorted by priority
   - Rescue teams can assign and update status

4. **Mesh Networking** (Offline Mode):
   - When internet unavailable, SOS messages relay via Bluetooth/Wi-Fi Direct
   - Messages propagate through nearby devices until reaching online node

## Priority Scoring

Priority = (Distress Text × 0.3) + (Voice Keywords × 0.25) + (Human Detection × 0.25) + (Location Risk × 0.2)

- **High Priority** (>0.7): Red alert, immediate response
- **Medium Priority** (0.4-0.7): Orange alert, quick response
- **Low Priority** (<0.4): Yellow alert, standard response

## Production Deployment

1. **Backend**: Deploy Flask app with Gunicorn + Nginx
2. **Mobile**: Build APK/AAB and publish to Play Store
3. **Dashboard**: Build React app and deploy to Vercel/Netlify
4. **Database**: Migrate from SQLite to PostgreSQL
5. **YOLOv8**: Pre-download model and optimize inference

## Future Enhancements

- [ ] Multi-language support for voice detection
- [ ] Integration with emergency services APIs
- [ ] Machine learning model training on disaster data
- [ ] Advanced mesh networking protocols
- [ ] Offline-first architecture with sync
- [ ] Push notifications for rescue teams

## License

MIT License - Use for hackathon and disaster response purposes

