#!/bin/bash

# Turf Runner Territory System - Quick Setup Script
# This script sets up the entire territory control system

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🗺️  Turf Runner Territory Control System Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if LocalStack is running
echo "📡 Checking LocalStack..."
if ! docker ps | grep -q localstack; then
    echo "⚠️  LocalStack is not running. Starting it now..."
    docker-compose up -d
    echo "⏳ Waiting for LocalStack to be ready..."
    sleep 5
else
    echo "✅ LocalStack is running"
fi

# Initialize database with territory tables
echo ""
echo "🗄️  Initializing database tables..."
cd backend
python3 db_init_territories.py

if [ $? -eq 0 ]; then
    echo "✅ Database initialized successfully"
else
    echo "❌ Database initialization failed"
    exit 1
fi

# Build Lambda functions
echo ""
echo "🔨 Building Lambda functions..."
cd ..
sam build

if [ $? -eq 0 ]; then
    echo "✅ Lambda functions built successfully"
else
    echo "❌ Lambda build failed"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✨ Setup Complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📋 What was created:"
echo "   • 3 Run Clubs (Miami Runners, Ocean Striders, Sunshine Squad)"
echo "   • 10 Miami Neighborhoods"
echo "   • Territory control tracking system"
echo ""
echo "🚀 Next Steps:"
echo ""
echo "   1. Start the backend API:"
echo "      $ sam local start-api --env-vars env.json"
echo ""
echo "   2. In a new terminal, start the frontend:"
echo "      $ cd frontend && npm run dev"
echo ""
echo "   3. Open your browser:"
echo "      $ open http://localhost:5173"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 Tip: Test the API with:"
echo "   $ curl http://localhost:3000/territories/miami | jq"
echo ""