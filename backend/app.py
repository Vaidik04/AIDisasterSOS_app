from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime, timezone
import uuid
import re
from collections import defaultdict
import sqlite3

app = Flask(__name__)
app.config['SECRET_KEY'] = 'disaster-response-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

CORS(app, resources={r"/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize database
def init_db():
    conn = sqlite3.connect('disaster_response.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS sos_messages
                 (id TEXT PRIMARY KEY, user_id TEXT, message TEXT, voice_file TEXT, 
                  image_file TEXT, video_file TEXT, latitude REAL, longitude REAL,
                  priority_score REAL, distress_detected BOOLEAN, keywords_detected TEXT,
                  humans_detected INTEGER, timestamp TEXT, status TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS rescue_teams
                 (id TEXT PRIMARY KEY, team_name TEXT, latitude REAL, longitude REAL,
                  status TEXT, capacity INTEGER, timestamp TEXT)''')
    conn.commit()
    conn.close()

init_db()

# AI Configuration
HELP_KEYWORDS = ['help', 'bacchao', 'fire', 'earthquake', 'flood', 'rescue', 'emergency', 
                 'trapped', 'injured', 'urgent', 'sos', 'save', 'danger', 'stuck']

# Priority scoring weights
PRIORITY_WEIGHTS = {
    'distress_text': 0.3,
    'voice_keywords': 0.25,
    'human_detection': 0.25,
    'location_risk': 0.2
}

# NLP-based distress detection
def detect_distress_nlp(text):
    """Detect distress from text using keyword matching and sentiment"""
    if not text:
        return False, 0.0
    
    text_lower = text.lower()
    
    # Keyword matching
    keyword_count = sum(1 for keyword in HELP_KEYWORDS if keyword in text_lower)
    keyword_score = min(keyword_count / 3.0, 1.0)  # Normalize to 0-1
    
    # Urgency indicators
    urgency_patterns = [
        r'\b(urgent|immediate|now|quick|fast)\b',
        r'\b(trapped|stuck|can\'t|cannot)\b',
        r'\b(injured|hurt|pain|bleeding)\b',
        r'\b(danger|dangerous|unsafe)\b'
    ]
    urgency_score = sum(1 for pattern in urgency_patterns if re.search(pattern, text_lower)) / len(urgency_patterns)
    
    # Exclamation and caps (emotional intensity)
    exclamation_score = min(text.count('!') / 3.0, 1.0)
    caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    caps_score = min(caps_ratio * 2, 1.0)
    
    # Combined distress score
    distress_score = (keyword_score * 0.4 + urgency_score * 0.3 + 
                     exclamation_score * 0.15 + caps_score * 0.15)
    
    is_distressed = distress_score > 0.3
    
    return is_distressed, distress_score

# Voice keyword detection
def detect_voice_keywords(audio_file_path):
    """Detect help keywords in voice (simplified - in production use speech-to-text)"""
    # Placeholder: In production, use Google Speech-to-Text or similar
    # For now, return mock detection
    detected = ['help', 'emergency']
    return detected, 0.7

# Human detection using YOLOv8 (placeholder - requires actual model)
def detect_humans_yolov8(image_path):
    """Detect humans in image using YOLOv8"""
    # Placeholder: In production, load YOLOv8 model and run inference
    # from ultralytics import YOLO
    # model = YOLO('yolov8n.pt')
    # results = model(image_path)
    # human_count = sum(1 for r in results[0].boxes if r.cls == 0)  # class 0 = person
    
    # Mock detection for now
    import random
    human_count = random.randint(0, 5)
    confidence = 0.85 if human_count > 0 else 0.1
    
    return human_count, confidence

# Calculate priority score
def calculate_priority_score(distress_text_score, voice_keywords_score, 
                            human_detection_score, location_risk_score=0.5):
    """Calculate overall priority score (0-1, higher = more urgent)"""
    priority = (
        distress_text_score * PRIORITY_WEIGHTS['distress_text'] +
        voice_keywords_score * PRIORITY_WEIGHTS['voice_keywords'] +
        human_detection_score * PRIORITY_WEIGHTS['human_detection'] +
        location_risk_score * PRIORITY_WEIGHTS['location_risk']
    )
    return min(priority, 1.0)

# API Routes
@app.route('/api/sos/send', methods=['POST'])
def send_sos():
    """Receive SOS message with optional media"""
    try:
        data = request.form.to_dict()
        files = request.files
        
        user_id = data.get('user_id', str(uuid.uuid4()))
        message = data.get('message', '')
        latitude = float(data.get('latitude', 0))
        longitude = float(data.get('longitude', 0))
        
        # Process text for distress detection
        is_distressed, distress_score = detect_distress_nlp(message)
        
        # Process voice file if present
        voice_keywords = []
        voice_score = 0.0
        voice_file_path = None
        if 'voice' in files:
            voice_file = files['voice']
            filename = secure_filename(f"{uuid.uuid4()}_{voice_file.filename}")
            voice_file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            voice_file.save(voice_file_path)
            voice_keywords, voice_score = detect_voice_keywords(voice_file_path)
        
        # Process image/video for human detection
        human_count = 0
        human_confidence = 0.0
        image_file_path = None
        video_file_path = None
        
        if 'image' in files:
            image_file = files['image']
            filename = secure_filename(f"{uuid.uuid4()}_{image_file.filename}")
            image_file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(image_file_path)
            human_count, human_confidence = detect_humans_yolov8(image_file_path)
        
        if 'video' in files:
            video_file = files['video']
            filename = secure_filename(f"{uuid.uuid4()}_{video_file.filename}")
            video_file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            video_file.save(video_file_path)
            # Extract frame and detect (simplified)
            human_count, human_confidence = detect_humans_yolov8(video_file_path)
        
        # Calculate priority score
        human_detection_score = min(human_count / 5.0, 1.0) * human_confidence
        location_risk = 0.5  # In production, use disaster zone data
        priority_score = calculate_priority_score(
            distress_score, voice_score, human_detection_score, location_risk
        )
        
        # Save to database
        sos_id = str(uuid.uuid4())
        conn = sqlite3.connect('disaster_response.db')
        c = conn.cursor()
        c.execute('''INSERT INTO sos_messages 
                     (id, user_id, message, voice_file, image_file, video_file,
                      latitude, longitude, priority_score, distress_detected,
                      keywords_detected, humans_detected, timestamp, status)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (sos_id, user_id, message, voice_file_path, image_file_path,
                   video_file_path, latitude, longitude, priority_score,
                   is_distressed, ','.join(voice_keywords), human_count,
                   datetime.now(timezone.utc).isoformat(), 'pending'))
        conn.commit()
        conn.close()
        
        # Emit real-time alert to dashboard
        socketio.emit('new_sos', {
            'id': sos_id,
            'user_id': user_id,
            'message': message,
            'latitude': latitude,
            'longitude': longitude,
            'priority_score': priority_score,
            'distress_detected': is_distressed,
            'humans_detected': human_count,
            'timestamp': datetime.now(timezone.utc).isoformat()
        })
        
        return jsonify({
            'success': True,
            'sos_id': sos_id,
            'priority_score': priority_score,
            'distress_detected': is_distressed,
            'humans_detected': human_count,
            'keywords_detected': voice_keywords
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sos/list', methods=['GET'])
def list_sos():
    """Get all SOS messages with filters"""
    status = request.args.get('status', 'all')
    min_priority = float(request.args.get('min_priority', 0))
    
    conn = sqlite3.connect('disaster_response.db')
    c = conn.cursor()
    
    query = 'SELECT * FROM sos_messages WHERE priority_score >= ?'
    params = [min_priority]
    
    if status != 'all':
        query += ' AND status = ?'
        params.append(status)
    
    query += ' ORDER BY priority_score DESC, timestamp DESC LIMIT 100'
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    messages = []
    for row in rows:
        messages.append({
            'id': row[0],
            'user_id': row[1],
            'message': row[2],
            'latitude': row[6],
            'longitude': row[7],
            'priority_score': row[8],
            'distress_detected': bool(row[9]),
            'keywords_detected': row[10].split(',') if row[10] else [],
            'humans_detected': row[11],
            'timestamp': row[12],
            'status': row[13]
        })
    
    return jsonify({'messages': messages})

@app.route('/api/heatmap/data', methods=['GET'])
def get_heatmap_data():
    """Get GPS heatmap data for dashboard"""
    conn = sqlite3.connect('disaster_response.db')
    c = conn.cursor()
    c.execute('''SELECT latitude, longitude, priority_score, humans_detected 
                 FROM sos_messages WHERE status = 'pending' ''')
    rows = c.fetchall()
    conn.close()
    
    heatmap_points = []
    for row in rows:
        heatmap_points.append({
            'lat': row[0],
            'lng': row[1],
            'intensity': row[2],  # priority_score as intensity
            'humans': row[3]
        })
    
    return jsonify({'points': heatmap_points})

@app.route('/api/rescue/teams', methods=['GET', 'POST'])
def manage_rescue_teams():
    """Get or register rescue teams"""
    if request.method == 'POST':
        data = request.json
        team_id = str(uuid.uuid4())
        conn = sqlite3.connect('disaster_response.db')
        c = conn.cursor()
        c.execute('''INSERT INTO rescue_teams 
                     (id, team_name, latitude, longitude, status, capacity, timestamp)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (team_id, data.get('team_name'), data.get('latitude', 0),
                   data.get('longitude', 0), data.get('status', 'available'),
                   data.get('capacity', 10), datetime.now(timezone.utc).isoformat()))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'team_id': team_id}), 201
    
    # GET
    conn = sqlite3.connect('disaster_response.db')
    c = conn.cursor()
    c.execute('SELECT * FROM rescue_teams WHERE status = "available"')
    rows = c.fetchall()
    conn.close()
    
    teams = []
    for row in rows:
        teams.append({
            'id': row[0],
            'team_name': row[1],
            'latitude': row[2],
            'longitude': row[3],
            'status': row[4],
            'capacity': row[5]
        })
    
    return jsonify({'teams': teams})

@app.route('/api/sos/<sos_id>/update-status', methods=['POST'])
def update_sos_status():
    """Update SOS message status (pending -> assigned -> rescued)"""
    data = request.json
    new_status = data.get('status')
    
    conn = sqlite3.connect('disaster_response.db')
    c = conn.cursor()
    c.execute('UPDATE sos_messages SET status = ? WHERE id = ?', (new_status, sos_id))
    conn.commit()
    conn.close()
    
    socketio.emit('sos_status_update', {'id': sos_id, 'status': new_status})
    
    return jsonify({'success': True})

# WebSocket events
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'message': 'Connected to disaster response system'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

