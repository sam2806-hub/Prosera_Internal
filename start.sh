#!/bin/bash

# Prosera AI Chatbot Quick Start Script

echo "🚀 Starting Prosera AI Chatbot..."
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies if requirements.txt is newer than last install
if [ requirements.txt -nt venv/pyvenv.cfg ]; then
    echo "📥 Installing/updating dependencies..."
    pip install -r requirements.txt
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from template..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "📝 Please edit .env file with your API keys before continuing."
        echo "   Required: OPENAI_API_KEY and PROSERA_API_TOKEN"
        read -p "Press Enter after updating .env file..."
    else
        echo "❌ .env.example not found. Please create .env file manually."
        exit 1
    fi
fi

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py makemigrations --noinput
python manage.py migrate --noinput

# Check if we should sync data
read -p "📊 Do you want to sync initial data from Prosera API? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🔄 Syncing order data..."
    python manage.py sync_prosera_data --enterprise-id 1
    
    echo "🧠 Generating initial insights..."
    python manage.py generate_insights --days 30
fi

# Start the development server
echo "🌐 Starting development server..."
echo "   Visit: http://127.0.0.1:8000"
echo "   Press Ctrl+C to stop"
echo ""

python manage.py runserver
