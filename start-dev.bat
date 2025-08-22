@echo off
REM SIM Analytics Platform - Development Startup Script for Windows

echo 🚀 Starting SIM Analytics Platform...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Check if .env file exists, if not create from template
if not exist .env (
    echo 📝 Creating .env file from template...
    copy .env.docker .env
    echo ✅ .env file created. Please review and update as needed.
)

REM Build and start services
echo 🔨 Building and starting services...

REM Start infrastructure services first
echo 📊 Starting database and cache services...
docker-compose up -d postgres redis

REM Wait for database to be ready
echo ⏳ Waiting for database to be ready...
timeout /t 10 /nobreak >nul

REM Run database migrations and seeding
echo 🌱 Setting up database...
docker-compose exec -T backend python -m alembic upgrade head
docker-compose exec -T backend python scripts/seed_database.py

REM Start application services
echo 🚀 Starting application services...
docker-compose up -d backend frontend

REM Show status
echo.
echo ✅ SIM Analytics Platform is starting up!
echo.
echo 📋 Service Status:
docker-compose ps

echo.
echo 🌐 Access URLs:
echo    Frontend:  http://localhost:3000
echo    Backend:   http://localhost:8000
echo    API Docs:  http://localhost:8000/docs
echo    Adminer:   http://localhost:8080 (with --profile tools)
echo.
echo 👤 Test Users:
echo    Admin:     admin@simanalytics.com / admin123
echo    Analyst:   analyst@simanalytics.com / analyst123
echo    Viewer:    viewer@simanalytics.com / viewer123
echo.
echo 📁 Sample Data:
echo    Sample CSV files available in uploads/samples/
echo.
echo ⏹️  To stop: docker-compose down
echo 🔄 To restart: docker-compose restart
echo 📊 To view logs: docker-compose logs -f [service]

pause
