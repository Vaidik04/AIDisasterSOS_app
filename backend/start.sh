#!/bin/bash
# Quick start script for Disaster Response Backend

echo "🚨 Starting Disaster Response Backend..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create uploads directory
mkdir -p uploads

# Run the app
echo "Starting Flask server on http://localhost:5000"
python app.py

