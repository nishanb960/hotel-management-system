#!/bin/bash
set -e

echo "🚀 Starting Hotel Management System..."

# Wait for MySQL
if [ -n "$DB_HOST" ]; then
    echo "⏳ Waiting for MySQL at $DB_HOST:$DB_PORT..."
    while ! nc -z $DB_HOST $DB_PORT; do
        sleep 1
    done
    echo "✅ MySQL is ready!"
fi

# Wait for Redis
if [ -n "$REDIS_HOST" ]; then
    echo "⏳ Waiting for Redis at $REDIS_HOST:$REDIS_PORT..."
    while ! nc -z $REDIS_HOST $REDIS_PORT; do
        sleep 1
    done
    echo "✅ Redis is ready!"
fi

# Create directories with proper permissions
mkdir -p /app/staticfiles /app/media /app/logs || true
chmod -R 755 /app/staticfiles /app/media /app/logs || true

# Run migrations
echo "📊 Running database migrations..."
python manage.py migrate --noinput || true

# Collect static files (skip if error)
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput --clear || echo "⚠️ Static files collection skipped"

# Create superuser if not exists
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    echo "👤 Creating superuser..."
    python manage.py shell <<EOF || true
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='$DJANGO_SUPERUSER_USERNAME').exists():
    User.objects.create_superuser(
        username='$DJANGO_SUPERUSER_USERNAME',
        email='$DJANGO_SUPERUSER_EMAIL',
        password='$DJANGO_SUPERUSER_PASSWORD'
    )
    print('✅ Superuser created successfully.')
else:
    print('ℹ️ Superuser already exists.')
EOF
fi

# Execute the command
echo "✅ Starting application..."
exec "$@"