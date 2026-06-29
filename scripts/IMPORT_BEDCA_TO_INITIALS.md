# Importador BEDCA -> Ingredients_Initials

Script para importar datos nutricionales de la base de datos BEDCA (Base de Datos Española de Composición de Alimentos) a la tabla `ingredients_initials` con generación automática de embeddings semánticos.

## Características

✅ **Importación eficiente**: Lee 969 alimentos de bedca_flat.db  
✅ **Embeddings locales**: Genera embeddings sin APIs externas usando jina-embeddings-v2-base-es  
✅ **Procesamiento por lotes**: Genera embeddings en lotes para mejor rendimiento  
✅ **Logging detallado**: Seguimiento completo del proceso  
✅ **Validación de datos**: Verifica datos nutricionales válidos  
✅ **Tracking de origen**: Almacena código original (code_origin) y fuente (BEDCA)

## Requisitos Previos

1. **Base de datos PostgreSQL**: Con tabla `ingredients_initials` creada
   ```bash
   alembic upgrade head
   ```

2. **Modelo descargado**: La primera ejecución descargará jina-embeddings-v2-base-es (~500MB)

3. **Base de datos BEDCA**: `data_ini/bedca_flat.db` debe existir

## Instalación

Las dependencias están en `requirements.txt`:
```bash
pip install -r requirements.txt
```

Dependencias principales:
- `sentence-transformers` - Para embeddings locales
- `torch` - Backend de computación
- `tqdm` - Barras de progreso

## Uso

### Opción 1: Script Shell (Recomendado)

```bash
cd /ruta/a/api_nutrition
bash scripts/import_bedca_to_initials.sh
```

### Opción 2: Script Python Directo

```bash
python scripts/import_bedca_to_initials.py \
    --sqlite data_ini/bedca_flat.db \
    --batch-size 50
```

### Opción 3: Desde Python

```python
from scripts.import_bedca_to_initials import BedcaImporter

importer = BedcaImporter(
    sqlite_path="data_ini/bedca_flat.db",
    batch_size=50
)
success = importer.run()
```

## Parámetros

| Parámetro | Default | Descripción |
|---|---|---|
| `--sqlite` | `data_ini/bedca_flat.db` | Ruta a la base de datos SQLite |
| `--batch-size` | `50` | Número de ingredientes por lote para embeddings |

## Campos Mapeados

De la tabla `foods` en SQLite a `ingredients_initials` en PostgreSQL:

| SQLite | PostgreSQL | Descripción |
|---|---|---|
| `code` | `code_origin` | Código único del alimento BEDCA |
| `product_name_es` | `name` | Nombre del producto |
| `group_name_es` | `category` | Categoría del alimento |
| `energy_kcal_100g` | `calories_per_100g` | Energía en kcal/100g |
| `protein_100g` | `proteins_per_100g` | Proteínas en g/100g |
| `fat_100g` | `fats_per_100g` | Grasas en g/100g |
| `carbohydrates_100g` | `carbs_per_100g` | Carbohidratos en g/100g |
| `fiber_100g` | `fiber_per_100g` | Fibra en g/100g |
| - | `origin` | Siempre `"BEDCA"` |
| - | `name_embedding` | Vector 768D generado con jina-embeddings-v2-base-es |
| - | `unit` | Siempre `"g"` (gramos) |
| - | `created_at` | Timestamp de importación |

## Ejemplo de Salida

```
==================================================
INICIANDO IMPORTACIÓN BEDCA -> INGREDIENTS_INITIALS
==================================================
2026-06-28 10:30:45,123 - __main__ - INFO - Se leyeron 969 alimentos de SQLite
2026-06-28 10:30:45,234 - __main__ - INFO - Se prepararon 950 ingredientes
2026-06-28 10:31:02,456 - __main__ - INFO - Generando 950 embeddings...
Lotes procesados: 100%|████████████| 19/19 [12:34<00:00, 39.68s/lotes]
2026-06-28 10:43:37,789 - __main__ - INFO - Se insertaron 950 ingredientes en la BD

==================================================
✅ IMPORTACIÓN COMPLETADA
   Total importado: 950 ingredientes
==================================================
```

## Verificar Datos Importados

```sql
-- Total de registros
SELECT COUNT(*) FROM ingredients_initials;

-- Ver algunos ejemplos
SELECT name, category, calories_per_100g, origin, code_origin 
FROM ingredients_initials 
LIMIT 10;

-- Búsqueda semántica (requiere extensión pgvector)
SELECT name, category, 1 - (name_embedding <=> 'Pollo fresco'::vector) AS similarity
FROM ingredients_initials
ORDER BY name_embedding <=> 'Pollo fresco'::vector
LIMIT 5;

-- Estadísticas
SELECT 
    COUNT(*) as total,
    COUNT(DISTINCT category) as categorias,
    AVG(calories_per_100g) as calorias_promedio
FROM ingredients_initials;
```

## Rendimiento

| Métrica | Valor |
|---|---|
| Tiempo total | ~15-20 minutos (primera ejecución) |
| Datos importados | 950 alimentos |
| Tamaño embeddings | 768 dimensiones × 950 registros |
| Memoria utilizada | ~1.5GB (modelo + datos) |

**Nota**: La primera ejecución es más lenta porque descarga el modelo (~500MB). Ejecuciones posteriores son más rápidas.

## Troubleshooting

### Error: "No se encontró bedca_flat.db"
```bash
# Verificar que exista el archivo
ls -lh data_ini/bedca_flat.db
```

### Error: "CUDA out of memory"
```bash
# Forzar uso de CPU
export CUDA_VISIBLE_DEVICES=""
bash scripts/import_bedca_to_initials.sh
```

### Error: "ModuleNotFoundError: No module named 'app'"
```bash
# Asegúrate de ejecutar desde la raíz del proyecto
cd /ruta/a/api_nutrition
python scripts/import_bedca_to_initials.py
```

### Error: "Database connection failed"
```bash
# Verifica que PostgreSQL esté corriendo
# Y que las variables de entorno estén correctas
echo $DATABASE_URL
```

### El script es muy lento
```bash
# Aumentar tamaño de lotes
python scripts/import_bedca_to_initials.py --batch-size 100
```

## Actualizar Datos

Si necesitas ejecutar la importación nuevamente, primero limpia la tabla:

```sql
-- Advertencia: esto elimina todos los datos
DELETE FROM ingredients_initials;
```

Luego ejecuta el script nuevamente.

## Ver Embeddings Generados

```python
from app.services.local_embedding_service import LocalEmbeddingService
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.ingredients_initials import IngredientsInitials

# Obtener servicio
service = LocalEmbeddingService.get_instance()

# Conectar a BD
engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

# Obtener un ingrediente
ingredient = db.query(IngredientsInitials).first()
print(f"Nombre: {ingredient.name}")
print(f"Embedding (primeros 5): {ingredient.name_embedding[:5]}")
print(f"Dimensión: {len(ingredient.name_embedding)}")

# Búsqueda semántica
similar = service.semantic_search(
    ingredient.name,
    [ing.name for ing in db.query(IngredientsInitials).limit(100).all()],
    top_k=5
)
print(f"Similares: {similar}")
```

## Roadmap

- [ ] Validación de integridad de datos
- [ ] Importación incremental (solo nuevos registros)
- [ ] Soporte para otros formatos de datos (CSV, JSON)
- [ ] Estadísticas detalladas por categoría
- [ ] Rollback automático en caso de error
- [ ] Paralelización de procesamiento de embeddings

## Referencias

- [BEDCA - Base de Datos Española de Composición de Alimentos](https://www.aesan.gob.es/AECOSAN/web/nutricion/detalle/aecosan_bedca.html)
- [Jina Embeddings](https://jina.ai/embeddings/)
- [Sentence Transformers](https://www.sbert.net/)
- [pgvector](https://github.com/pgvector/pgvector)
