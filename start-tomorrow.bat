@echo off
echo =================================================================
echo  SIM Analytics Dashboard - Development Startup Script
echo  Created: July 29, 2025
echo =================================================================
echo.

echo [1/3] Starting Docker containers...
docker-compose up -d
echo.

echo [2/3] Waiting for services to be ready...
timeout /t 10 /nobreak > nul
echo.

echo [3/3] Starting frontend development server...
echo Frontend will be available at: http://localhost:3000
echo Backend API will be available at: http://localhost:8000
echo.

echo Starting Vite dev server...
npm run dev

echo.
echo =================================================================
echo All services started successfully!
echo =================================================================
pause
