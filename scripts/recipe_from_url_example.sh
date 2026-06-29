#!/bin/bash
# Script de ejemplo para procesar una receta desde URL

# Configura tu clave de API aquí o usa variable de entorno
# export GEMINI_API_KEY="tu_clave_api_aqui"

# Ejemplos de uso:

echo "=== Script: Procesar Receta desde URL ==="
echo ""
echo "Ejemplos de uso:"
echo ""
echo "1. Con clave en parámetro:"
echo "   python scripts/recipe_from_url.py 'https://www.allrecipes.com/recipe/...' --gemini-key 'AIzaSyD...'"
echo ""
echo "2. Con variable de entorno:"
echo "   export GEMINI_API_KEY='AIzaSyD...'"
echo "   python scripts/recipe_from_url.py 'https://www.allrecipes.com/recipe/...'"
echo ""
echo "3. Con API remota:"
echo "   python scripts/recipe_from_url.py 'https://www.receta.es/...' --gemini-key 'AIzaSyD...' --api-url 'http://api.ejemplo.com:8000'"
echo ""
echo "=== Requisitos ==="
echo "pip install google-generativeai beautifulsoup4 requests"
echo ""
echo "=== Variables de entorno ==="
echo "GEMINI_API_KEY: Tu clave API de Google Gemini"
echo ""
