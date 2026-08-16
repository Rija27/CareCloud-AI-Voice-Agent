# CareCloud Patient Registration System - Quick Start Setup (Windows PowerShell)
# Run this script from the root directory

Write-Host "======================================"
Write-Host "CareCloud Setup Script (Windows)"
Write-Host "======================================"
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..."

# Check Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python not found. Please install Python 3.12+ from https://www.python.org"
    exit 1
}

# Check Node
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Node.js not found. Please install Node.js 18+ from https://nodejs.org"
    exit 1
}

Write-Host "✓ Prerequisites check passed"
Write-Host ""

# Backend setup
Write-Host "======================================"
Write-Host "Setting up Backend"
Write-Host "======================================"
Write-Host ""

Set-Location backend

# Create virtual environment
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..."
    python -m venv venv
}

# Activate virtual environment
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "Installing backend dependencies..."
pip install -r requirements.txt -q

# Copy .env if not exists
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..."
    Copy-Item .env.example .env
    Write-Host "⚠️  Please update .env with your configuration"
}

Write-Host "✓ Backend setup complete"
Write-Host ""

# Frontend setup
Set-Location ../frontend

Write-Host "======================================"
Write-Host "Setting up Frontend"
Write-Host "======================================"
Write-Host ""

Write-Host "Installing frontend dependencies..."
npm install -q

# Copy .env if not exists
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..."
    Copy-Item .env.example .env
}

Write-Host "✓ Frontend setup complete"
Write-Host ""

Write-Host "======================================"
Write-Host "Setup Complete!"
Write-Host "======================================"
Write-Host ""
Write-Host "Next steps:"
Write-Host "1. Update backend\.env with your configuration (especially DATABASE_URL)"
Write-Host "2. Run: cd backend && alembic upgrade head"
Write-Host "3. Run: cd backend && python -m uvicorn app.main:app --reload"
Write-Host "4. In another terminal: cd frontend && npm run dev"
Write-Host "5. Visit: http://localhost:5173"
Write-Host ""
