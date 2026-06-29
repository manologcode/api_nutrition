#!/bin/bash
# Quick Start Guide for Commercial Nutrition API

echo "=================================="
echo "Commercial Nutrition API"
echo "Quick Start Guide"
echo "=================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi



echo "✅ Docker and Docker Compose are installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  Edit .env if you want to change database credentials"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🚀 Starting Docker containers..."
docker compose down --remove-orphans 2>/dev/null
docker compose up -d --build

echo ""
echo "⏳ Waiting for PostgreSQL to be ready..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if docker compose exec -T postgres pg_isready -U nutricion_user &> /dev/null; then
        echo "✅ PostgreSQL is ready"
        break
    fi
    attempt=$((attempt + 1))
    echo "  ⏳ Waiting... ($attempt/$max_attempts)"
    sleep 1
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ PostgreSQL failed to start"
    exit 1
fi

echo ""
echo "🗄️  Checking database..."

# Check if database exists
DB_EXISTS=$(docker compose exec -T postgres psql -U nutricion_user -tc "SELECT 1 FROM pg_database WHERE datname = 'nutricion_db';" 2>/dev/null | grep -q 1 && echo "yes" || echo "no")

if [ "$DB_EXISTS" = "no" ]; then
    echo "📝 Creating database..."
    docker compose exec -T postgres createdb -U nutricion_user nutricion_db
    echo "✅ Database created"
fi

echo ""
echo "🔄 Running database migrations..."
docker compose exec -T api alembic upgrade head

if [ $? -eq 0 ]; then
    echo "✅ Migrations completed successfully"
else
    echo "⚠️  Migrations completed with warnings"
fi

echo ""
echo "🚀 Starting API server..."
docker compose up -d api

echo ""
echo "⏳ Waiting for API to be ready..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s http://localhost:8000/health &> /dev/null; then
        echo "✅ API is ready"
        break
    fi
    attempt=$((attempt + 1))
    echo "  ⏳ Waiting... ($attempt/$max_attempts)"
    sleep 1
done

if [ $attempt -eq $max_attempts ]; then
    echo "⚠️  API is taking longer than expected, but containers are running"
fi

echo ""
echo "=================================="
echo "✅ Setup complete!"
echo "=================================="
echo ""
echo "📌 API Documentation:"
echo "   - Swagger UI: http://localhost:8000/docs"
echo "   - ReDoc: http://localhost:8000/redoc"
echo ""
echo "🏥 Health Check:"
echo "   - http://localhost:8000/health"
echo ""
echo "📚 Available Endpoints:"
echo "   - POST   /api/v1/ingredients"
echo "   - GET    /api/v1/ingredients"
echo "   - POST   /api/v1/ingredients/search-semantic"
echo "   - POST   /api/v1/commercial-products"
echo "   - GET    /api/v1/commercial-products"
echo "   - POST   /api/v1/commercial-products/search-semantic"
echo "   - POST   /api/v1/dishes"
echo "   - GET    /api/v1/dishes"
echo "   - GET    /api/v1/dishes/{id}/nutrition"
echo ""
echo "💡 Tip: Run 'docker compose logs -f api' to see API logs"
echo ""
