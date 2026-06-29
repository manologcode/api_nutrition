#!/bin/bash

# Ejemplos de solicitudes cURL para la API de búsqueda semántica
# Asegúrate de que la API esté corriendo en http://localhost:8000

API_URL="http://localhost:8000/api/v1/ingredients-initials"

echo "╔═══════════════════════════════════════════════════════════════════╗"
echo "║        SEMANTIC SEARCH API - cURL Examples                        ║"
echo "╚═══════════════════════════════════════════════════════════════════╝"
echo ""

# Función auxiliar para mostrar ejemplos
show_example() {
    local title=$1
    local command=$2
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "📝 $title"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Command:"
    echo "  $command"
    echo ""
}

# 1. Búsqueda semántica básica
show_example \
    "1. BÚSQUEDA SEMÁNTICA BÁSICA" \
    "curl -X POST '$API_URL/search/semantic' \
  -H 'Content-Type: application/json' \
  -d '{
    \"query\": \"Pollo fresco\",
    \"limit\": 5,
    \"min_similarity\": 0.5
  }' | jq ."

# 2. Búsqueda más específica
show_example \
    "2. BÚSQUEDA ESPECÍFICA (Mayor similitud)" \
    "curl -X POST '$API_URL/search/semantic' \
  -H 'Content-Type: application/json' \
  -d '{
    \"query\": \"Carne de res magra\",
    \"limit\": 3,
    \"min_similarity\": 0.7
  }' | jq ."

# 3. Búsqueda general (Menor similitud)
show_example \
    "3. BÚSQUEDA GENERAL (Menor similitud)" \
    "curl -X POST '$API_URL/search/semantic' \
  -H 'Content-Type: application/json' \
  -d '{
    \"query\": \"Comida saludable\",
    \"limit\": 10,
    \"min_similarity\": 0.4
  }' | jq ."

# 4. Obtener estadísticas
show_example \
    "4. ESTADÍSTICAS DE BÚSQUEDA" \
    "curl -s '$API_URL/search/stats?query=Tomate' | jq ."

# 5. Listar categorías
show_example \
    "5. LISTAR CATEGORÍAS DISPONIBLES" \
    "curl -s '$API_URL/search/categories' | jq ."

# 6. Listar ingredientes de una categoría
show_example \
    "6. LISTAR INGREDIENTES POR CATEGORÍA" \
    "curl -s '$API_URL?category=Cárnicos+y+derivados&limit=10' | jq ."

# 7. Obtener ingrediente por ID
show_example \
    "7. OBTENER INGREDIENTE POR ID" \
    "curl -s '$API_URL/1' | jq ."

# 8. Crear nuevo ingrediente
show_example \
    "8. CREAR NUEVO INGREDIENTE" \
    "curl -X POST '$API_URL' \
  -H 'Content-Type: application/json' \
  -d '{
    \"name\": \"Espinaca fresca\",
    \"calories_per_100g\": 23,
    \"proteins_per_100g\": 2.7,
    \"fats_per_100g\": 0.4,
    \"carbs_per_100g\": 3.6,
    \"fiber_per_100g\": 0.7,
    \"category\": \"Frutas y verduras\",
    \"unit\": \"g\",
    \"origin\": \"Manual\",
    \"code_origin\": \"ESP001\"
  }' | jq ."

# 9. Actualizar ingrediente
show_example \
    "9. ACTUALIZAR INGREDIENTE" \
    "curl -X PUT '$API_URL/1' \
  -H 'Content-Type: application/json' \
  -d '{
    \"category\": \"Vegetales frescos\",
    \"calories_per_100g\": 25
  }' | jq ."

# 10. Eliminar ingrediente
show_example \
    "10. ELIMINAR INGREDIENTE" \
    "curl -X DELETE '$API_URL/999'"

# 11. Búsqueda con filtros combinados
show_example \
    "11. LISTAR CON FILTROS MÚLTIPLES" \
    "curl -s '$API_URL?category=Cereales+y+derivados&origin=BEDCA&limit=5' | jq ."

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "💡 TIPS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "• Usar 'jq' para formatear JSON: command | jq ."
echo "• Usar 'jq .results' para solo resultados: command | jq '.results[]'"
echo "• Usar 'jq -r' para salida sin comillas: command | jq -r '.query'"
echo "• Para ver solo nombres: command | jq '.results[] | {name, similarity}'"
echo ""
echo "Ejemplos con jq:"
echo ""
echo "  # Ver solo nombres y similitud"
echo "  curl -s ... | jq '.results[] | {name, similarity}'"
echo ""
echo "  # Contar resultados"
echo "  curl -s ... | jq '.results | length'"
echo ""
echo "  # Filtrar por similitud > 0.8"
echo "  curl -s ... | jq '.results[] | select(.similarity > 0.8)'"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔍 PRUEBA RÁPIDA"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Ejecuta este comando para hacer una búsqueda de prueba:"
echo ""
echo "  curl -X POST '$API_URL/search/semantic' \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"query\": \"Arroz\", \"limit\": 5, \"min_similarity\": 0.5}' | jq ."
echo ""
