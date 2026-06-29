#!/bin/bash
# Quick start guide for import scripts

cd "$(dirname "$0")/.."

echo "========================================="
echo "   Data Import Setup Instructions"
echo "========================================="
echo ""

# Check Docker
if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker first."
    exit 1
fi

echo "✅ Docker found"
echo ""

# Check if API is running
echo "Checking if PostgreSQL is running..."
docker compose ps | grep -q postgres

if [ $? -ne 0 ]; then
    echo "❌ PostgreSQL container is not running."
    echo ""
    echo "Start it with:"
    echo "  docker compose up -d"
    exit 1
fi

echo "✅ PostgreSQL is running"
echo ""

# Show import options
echo "========================================="
echo "   Available Import Options"
echo "========================================="
echo ""
echo "1. Import Alcampo Products (Recommended)"
echo "   ./scripts/import_alcampo.sh"
echo ""
echo "2. Dry run (preview before importing)"
echo "   ./scripts/import_alcampo.sh --dry-run"
echo ""
echo "3. Generic import (other supermarkets)"
echo "   python scripts/import_from_sqlite.py --help"
echo ""
echo "For detailed documentation:"
echo "   cat scripts/README.md"
echo ""
echo "========================================="
