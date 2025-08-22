#!/bin/bash
# SIM Analytics Platform - Development Startup Script

set -e

echo "🚀 Starting SIM Analytics Platform..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if .env file exists, if not create from template
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.docker .env
    echo "✅ .env file created. Please review and update as needed."
fi

# Build and start services
echo "🔨 Building and starting services..."

# Start infrastructure services first
echo "📊 Starting database and cache services..."
docker-compose up -d postgres redis

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run database migrations and seeding
echo "🌱 Setting up database..."
docker-compose exec -T backend python -m alembic upgrade head
docker-compose exec -T backend python scripts/seed_database.py

# Start application services
echo "🚀 Starting application services..."
docker-compose up -d backend frontend

# Show status
echo ""
echo "✅ SIM Analytics Platform is starting up!"
echo ""
echo "📋 Service Status:"
docker-compose ps

echo ""
echo "🌐 Access URLs:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo "   Adminer:   http://localhost:8080 (with --profile tools)"
echo ""
echo "👤 Test Users:"
echo "   Admin:     admin@simanalytics.com / admin123"
echo "   Analyst:   analyst@simanalytics.com / analyst123"
echo "   Viewer:    viewer@simanalytics.com / viewer123"
echo ""
echo "📁 Sample Data:"
echo "   Sample CSV files available in uploads/samples/"
echo ""
echo "⏹️  To stop: docker-compose down"
echo "🔄 To restart: docker-compose restart"
echo "📊 To view logs: docker-compose logs -f [service]"
