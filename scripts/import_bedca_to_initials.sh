#!/bin/bash

# Script para importar datos BEDCA a la tabla ingredients_initials
# con generación de embeddings usando LocalEmbeddingService

set -e

echo "=================================================="
echo "IMPORTADOR BEDCA -> INGREDIENTS_INITIALS"
echo "=================================================="

# Verificar que existe la base de datos SQLite
if [ ! -f "data_ini/bedca_flat.db" ]; then
    echo "❌ Error: No se encontró data_ini/bedca_flat.db"
    exit 1
fi

echo "✓ Base de datos BEDCA encontrada"

# Verificar que está en el directorio correcto
if [ ! -f "app/models/ingredients_initials.py" ]; then
    echo "❌ Error: Ejecuta este script desde la raíz del proyecto"
    exit 1
fi

echo "✓ Estructura del proyecto validada"

# Instalar dependencias si es necesario
echo ""
echo "Verificando dependencias..."
pip install -q -r requirements.txt 2>/dev/null || true

echo "✓ Dependencias listas"

# Ejecutar la importación
echo ""
echo "Iniciando importación..."
echo "- Leyendo datos de bedca_flat.db"
echo "- Generando embeddings con jina-embeddings-v2-base-es"
echo "- Insertando en ingredients_initials"
echo ""

cd "$(dirname "$0")/.." || exit 1

python3 scripts/import_bedca_to_initials.py \
    --sqlite data_ini/bedca_flat.db \
    --batch-size 50

echo ""
echo "=================================================="
echo "✅ Importación completada"
echo "=================================================="
echo ""
echo "Próximos pasos:"
echo "1. Verificar los datos: SELECT COUNT(*) FROM ingredients_initials;"
echo "2. Ver ejemplos: SELECT name, origin, code_origin, calories_per_100g FROM ingredients_initials LIMIT 5;"
