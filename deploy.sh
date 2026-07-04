#!/bin/bash
echo "🚀 Starting deployment of Hotel Management System"

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found! Please create one."
    exit 1
fi

# Build images
echo "📦 Building Docker images..."
docker-compose build

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for database
echo "⏳ Waiting for database..."
sleep 10

# Run migrations
echo "📊 Running database migrations..."
docker-compose exec web python manage.py migrate --noinput

# Collect static files
echo "📁 Collecting static files..."
docker-compose exec web python manage.py collectstatic --noinput

echo "✅ Deployment complete!"
echo "🌐 Access the application at: http://localhost:8000"
echo "🔑 Admin panel: http://localhost:8000/admin"