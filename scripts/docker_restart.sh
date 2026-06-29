#!/bin/bash

# Script para limpiar y reiniciar Docker Compose
# Esto elimina los contenedores viejos y volúmenes para evitar conflictos

set -e

echo "🧹 Limpiando contenedores y volúmenes antiguos..."
echo ""

# Detener contenedores
echo "Deteniendo contenedores..."
docker compose down --volumes || true

echo ""
echo "✅ Contenedores y volúmenes eliminados"
echo ""

# Reconstruir imágenes
echo "🔨 Reconstruyendo imágenes..."
docker compose build --no-cache

echo ""
echo "✅ Imágenes reconstruidas"
echo ""

# Iniciar contenedores
echo "🚀 Iniciando contenedores..."
docker compose up -d

echo ""
echo "✅ Contenedores iniciados"
echo ""

# Esperar a que PostgreSQL esté listo
echo "⏳ Esperando a PostgreSQL..."
sleep 10

# Mostrar logs
echo ""
echo "📋 Últimos logs:"
docker compose logs -f api --tail=50
