#!/bin/bash

# Script de prueba para validar la configuración antes de importar

echo "=================================================="
echo "VALIDADOR DE CONFIGURACIÓN - IMPORT BEDCA"
echo "=================================================="
echo ""

errors=0

# 1. Verificar estructura del proyecto
echo "1. Verificando estructura del proyecto..."
if [ ! -f "app/models/ingredients_initials.py" ]; then
    echo "   ❌ No se encontró app/models/ingredients_initials.py"
    ((errors++))
else
    echo "   ✓ Modelo IngredientsInitials encontrado"
fi

if [ ! -f "app/services/local_embedding_service.py" ]; then
    echo "   ❌ No se encontró app/services/local_embedding_service.py"
    ((errors++))
else
    echo "   ✓ LocalEmbeddingService encontrado"
fi

# 2. Verificar base de datos SQLite
echo ""
echo "2. Verificando base de datos BEDCA..."
if [ ! -f "data_ini/bedca_flat.db" ]; then
    echo "   ❌ No se encontró data_ini/bedca_flat.db"
    ((errors++))
else
    echo "   ✓ Archivo BEDCA encontrado"
    size=$(du -h "data_ini/bedca_flat.db" | cut -f1)
    echo "     Tamaño: $size"
fi

# 3. Verificar tabla en PostgreSQL
echo ""
echo "3. Verificando conexión a PostgreSQL..."
python3 << 'EOF'
import sys
try:
    from app.config import settings
    from sqlalchemy import create_engine, inspect
    
    engine = create_engine(str(settings.DATABASE_URL))
    inspector = inspect(engine)
    
    if 'ingredients_initials' in inspector.get_table_names():
        print("   ✓ Tabla ingredients_initials existe")
        
        # Ver columnas
        columns = inspector.get_columns('ingredients_initials')
        print(f"     Columnas: {', '.join([c['name'] for c in columns])}")
    else:
        print("   ❌ Tabla ingredients_initials no existe")
        print("     Ejecuta: alembic upgrade head")
        sys.exit(1)
        
except Exception as e:
    print(f"   ❌ Error conectando a PostgreSQL: {e}")
    print("     Verifica DATABASE_URL en .env")
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    ((errors++))
fi

# 4. Verificar dependencias Python
echo ""
echo "4. Verificando dependencias Python..."
python3 << 'EOF'
import sys
missing = []

try:
    import sentence_transformers
    print("   ✓ sentence-transformers instalado")
except ImportError:
    print("   ❌ sentence-transformers no instalado")
    missing.append("sentence-transformers")

try:
    import torch
    print("   ✓ torch instalado")
except ImportError:
    print("   ❌ torch no instalado")
    missing.append("torch")

try:
    import tqdm
    print("   ✓ tqdm instalado")
except ImportError:
    print("   ❌ tqdm no instalado")
    missing.append("tqdm")

if missing:
    print(f"\n   Para instalar: pip install {' '.join(missing)}")
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    ((errors++))
fi

# 5. Verificar el script de importación
echo ""
echo "5. Verificando script de importación..."
if [ ! -f "scripts/import_bedca_to_initials.py" ]; then
    echo "   ❌ No se encontró scripts/import_bedca_to_initials.py"
    ((errors++))
else
    echo "   ✓ Script import_bedca_to_initials.py encontrado"
    
    # Verificar sintaxis
    python3 -m py_compile scripts/import_bedca_to_initials.py 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "   ✓ Sintaxis válida"
    else
        echo "   ❌ Error de sintaxis en el script"
        ((errors++))
    fi
fi

# Resumen
echo ""
echo "=================================================="
if [ $errors -eq 0 ]; then
    echo "✅ TODAS LAS VALIDACIONES PASARON"
    echo "=================================================="
    echo ""
    echo "Puedes ejecutar la importación con:"
    echo "  bash scripts/import_bedca_to_initials.sh"
    echo ""
    exit 0
else
    echo "❌ SE ENCONTRARON $errors ERRORES"
    echo "=================================================="
    echo ""
    echo "Por favor, resuelve los errores arriba e intenta de nuevo"
    exit 1
fi
