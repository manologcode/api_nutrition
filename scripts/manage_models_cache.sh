#!/bin/bash
# Script para gestionar el caché de modelos de embeddings

set -e

case "${1:-help}" in
    clean)
        echo "🧹 Limpiando caché de modelos..."
        docker volume rm nutrition_api_models_cache 2>/dev/null || true
        echo "✅ Caché de modelos limpio"
        ;;
    list)
        echo "📦 Volúmenes Docker activos:"
        docker volume ls | grep -i models || echo "No hay volúmenes de modelos"
        ;;
    inspect)
        echo "🔍 Información del volumen models_cache:"
        docker volume inspect nutrition_api_models_cache 2>/dev/null || echo "Volumen no encontrado"
        ;;
    help|*)
        cat << EOF
Gestor de Caché de Modelos de Embeddings

Uso: bash scripts/manage_models_cache.sh [comando]

Comandos:
  clean    - Elimina el volumen de caché (descargará modelos en próxima ejecución)
  list     - Lista los volúmenes de Docker relacionados
  inspect  - Muestra información detallada del volumen
  help     - Muestra este mensaje

Ejemplos:
  bash scripts/manage_models_cache.sh clean
  bash scripts/manage_models_cache.sh list
  bash scripts/manage_models_cache.sh inspect

Notas:
  - El caché persiste entre reconstrucciones de imagen
  - El modelo se descarga solo la primera vez (~500MB)
  - Las reconstrucciones subsecuentes serán mucho más rápidas
EOF
        ;;
esac
