#!/bin/bash
# SaluLink Specialist Aid Documentation App Startup Script

echo "🏥 Starting SaluLink Specialist Aid Documentation App..."
echo "=================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if required files exist
if [ ! -f "Respiratory System Condtions.csv" ]; then
    echo "❌ Missing required file: Respiratory System Condtions.csv"
    exit 1
fi

if [ ! -f "Respiratory System Treatment.csv .csv" ]; then
    echo "❌ Missing required file: Respiratory System Treatment.csv .csv"
    exit 1
fi

# Create necessary directories
mkdir -p uploads generated_pdfs templates

# Check if virtual environment exists, if not create one
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Run the application
echo "🚀 Starting the application..."
echo "   Open your browser and navigate to: http://localhost:5000"
echo "   Press Ctrl+C to stop the application"
echo ""

python3 app.py
