import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import { io } from 'socket.io-client';
import axios from 'axios';
import 'leaflet/dist/leaflet.css';
import './App.css';

const API_URL = 'http://localhost:5000';
const socket = io(API_URL);

function App() {
  const [sosMessages, setSosMessages] = useState([]);
  const [heatmapData, setHeatmapData] = useState([]);
  const [stats, setStats] = useState({
    total: 0,
    highPriority: 0,
    pending: 0,
    rescued: 0
  });

  useEffect(() => {
    loadSosMessages();
    loadHeatmapData();
    
    // Real-time updates with sound notification
    socket.on('new_sos', (data) => {
      // Play notification sound
      playNotificationSound();
      // Show browser notification if permission granted
      if (Notification.permission === 'granted') {
        new Notification('🚨 New SOS Alert!', {
          body: `Priority: ${(data.priority_score * 100).toFixed(0)}% - ${data.message || 'Emergency'}`,
          icon: '/favicon.ico',
          tag: data.id
        });
      }
      
      setSosMessages(prev => [data, ...prev]);
      updateHeatmap();
      updateStats();
      
      // Visual flash effect
      document.body.style.backgroundColor = '#ffebee';
      setTimeout(() => {
        document.body.style.backgroundColor = '';
      }, 500);
    });

    socket.on('sos_status_update', (data) => {
      setSosMessages(prev =>
        prev.map(msg => msg.id === data.id ? { ...msg, status: data.status } : msg)
      );
      updateStats();
    });

    socket.on('connect', () => {
      console.log('✅ Connected to backend');
    });

    socket.on('disconnect', () => {
      console.log('❌ Disconnected from backend');
    });

    // Request notification permission
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission();
    }

    const interval = setInterval(() => {
      loadSosMessages();
      loadHeatmapData();
    }, 5000);

    return () => {
      clearInterval(interval);
      socket.disconnect();
    };
  }, []);

  const loadSosMessages = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/sos/list`);
      setSosMessages(response.data.messages);
      updateStats(response.data.messages);
    } catch (error) {
      console.error('Error loading SOS messages:', error);
    }
  };

  const loadHeatmapData = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/heatmap/data`);
      setHeatmapData(response.data.points);
    } catch (error) {
      console.error('Error loading heatmap:', error);
    }
  };

  const updateHeatmap = () => {
    loadHeatmapData();
  };

  const updateStats = (messages = sosMessages) => {
    const total = messages.length;
    const highPriority = messages.filter(m => m.priority_score > 0.7).length;
    const pending = messages.filter(m => m.status === 'pending').length;
    const rescued = messages.filter(m => m.status === 'rescued').length;
    
    setStats({ total, highPriority, pending, rescued });
  };

  const updateSosStatus = async (sosId, newStatus) => {
    try {
      await axios.post(`${API_URL}/api/sos/${sosId}/update-status`, {
        status: newStatus
      });
      loadSosMessages();
    } catch (error) {
      console.error('Error updating status:', error);
    }
  };

  const playNotificationSound = () => {
    // Create a simple beep sound
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.frequency.value = 800;
    oscillator.type = 'sine';
    
    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.5);
  };

  const getPriorityColor = (score) => {
    if (score > 0.7) return 'red';
    if (score > 0.4) return 'orange';
    return 'yellow';
  };

  return (
    <div className="App">
      {socket.connected ? (
        <div className="connection-status connected">🟢 Connected</div>
      ) : (
        <div className="connection-status disconnected">🔴 Disconnected</div>
      )}
      <header className="App-header">
        <h1>🚨 Disaster Response Dashboard</h1>
        <p style={{ marginTop: '10px', fontSize: '0.9em', opacity: 0.9 }}>
          Real-time SOS monitoring • Live updates every 5 seconds
        </p>
      </header>

      <div className="stats-container">
        <div className="stat-card">
          <h3>Total SOS</h3>
          <p className="stat-number">{stats.total}</p>
        </div>
        <div className="stat-card high-priority">
          <h3>High Priority</h3>
          <p className="stat-number">{stats.highPriority}</p>
        </div>
        <div className="stat-card pending">
          <h3>Pending</h3>
          <p className="stat-number">{stats.pending}</p>
        </div>
        <div className="stat-card rescued">
          <h3>Rescued</h3>
          <p className="stat-number">{stats.rescued}</p>
        </div>
      </div>

      <div className="dashboard-content">
        <div className="map-container">
          <h2>GPS Heatmap</h2>
          <MapContainer
            center={[20.5937, 78.9629]} // India center
            zoom={5}
            style={{ height: '500px', width: '100%' }}
          >
            <TileLayer
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              attribution='&copy; OpenStreetMap contributors'
            />
            {heatmapData.map((point, index) => (
              <CircleMarker
                key={index}
                center={[point.lat, point.lng]}
                radius={point.intensity * 20}
                pathOptions={{
                  color: getPriorityColor(point.intensity),
                  fillColor: getPriorityColor(point.intensity),
                  fillOpacity: 0.6
                }}
              >
                <Popup>
                  <div>
                    <strong>Priority: {(point.intensity * 100).toFixed(0)}%</strong><br />
                    Humans detected: {point.humans}
                  </div>
                </Popup>
              </CircleMarker>
            ))}
          </MapContainer>
        </div>

        <div className="alerts-container">
          <h2>Real-time Alerts</h2>
          <div className="alerts-list">
            {sosMessages
              .filter(msg => msg.status === 'pending')
              .sort((a, b) => b.priority_score - a.priority_score)
              .map((message) => (
                <div
                  key={message.id}
                  className={`alert-card priority-${getPriorityColor(message.priority_score)}`}
                >
                  <div className="alert-header">
                    <span className="priority-badge">
                      Priority: {(message.priority_score * 100).toFixed(0)}%
                    </span>
                    {message.distress_detected && (
                      <span className="distress-badge">⚠️ Distress Detected</span>
                    )}
                  </div>
                  <p className="alert-message">{message.message || 'No message'}</p>
                  <div className="alert-details">
                    <span>📍 {message.latitude.toFixed(4)}, {message.longitude.toFixed(4)}</span>
                    {message.humans_detected > 0 && (
                      <span>👥 {message.humans_detected} humans detected</span>
                    )}
                    {message.keywords_detected && message.keywords_detected.length > 0 && (
                      <span>🔑 Keywords: {message.keywords_detected.join(', ')}</span>
                    )}
                  </div>
                  <div className="alert-actions">
                    <button
                      onClick={() => updateSosStatus(message.id, 'assigned')}
                      className="btn-assign"
                    >
                      Assign Team
                    </button>
                    <button
                      onClick={() => updateSosStatus(message.id, 'rescued')}
                      className="btn-rescued"
                    >
                      Mark Rescued
                    </button>
                  </div>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;

