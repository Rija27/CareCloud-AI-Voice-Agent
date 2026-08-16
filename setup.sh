#!/bin/bash
# CareCloud Patient Registration System - Quick Start Setup
# Run this script from the root directory

set -e

echo "======================================"
echo "CareCloud Setup Script"
echo "======================================"
echo ""

# Check prerequisites
echo "Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 not found. Please install Python 3.12+"
    exit 1
fi

if ! command -v psql &> /dev/null; then
    echo "Warning: PostgreSQL not found. Please install PostgreSQL 14+"
fi

if ! command -v node &> /dev/null; then
    echo "Error: Node.js not found. Please install Node.js 18+"
    exit 1
fi

echo "✓ Prerequisites check passed"
echo ""

# Backend setup
echo "======================================"
echo "Setting up Backend"
echo "======================================"
echo ""

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate

# Install dependencies
echo "Installing backend dependencies..."
pip install -r requirements.txt -q

# Copy .env if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

echo "✓ Backend setup complete"
echo ""

# Frontend setup
cd ../frontend

echo "======================================"
echo "Setting up Frontend"
echo "======================================"
echo ""

echo "Installing frontend dependencies..."
npm install -q

# Copy .env if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
fi

echo "✓ Frontend setup complete"
echo ""

echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Update backend/.env with your configuration (especially DATABASE_URL)"
echo "2. Run: cd backend && alembic upgrade head"
echo "3. Run: cd backend && python -m uvicorn app.main:app --reload"
echo "4. In another terminal: cd frontend && npm run dev"
echo "5. Visit: http://localhost:5173"
echo ""
