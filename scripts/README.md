# Scripts de Importación de Datos y Procesamiento

Este directorio contiene scripts para importar productos de bases de datos SQLite (de diferentes supermercados) a la BD PostgreSQL del API, así como scripts para procesar y enriquecer los datos.

## Scripts Disponibles

### 1. `import_alcampo.py` - Importación de Alcampo (Recomendado)

Script especializado para importar productos de la base de datos SQLite de Alcampo.

**Ubicación de BD Alcampo:**
```
ideas/openclaw3.manolog.es/alcampo_nutricion.db
```

#### Uso Básico

```bash
# Desde la carpeta api_comercial
python scripts/import_alcampo.py
```

#### Opciones

```bash
# Ver ayuda
python scripts/import_alcampo.py --help

# Dry run (simular importación sin guardar)
python scripts/import_alcampo.py --dry-run

# Cambiar tamaño de lote
python scripts/import_alcampo.py --batch-size 200

# Especificar ruta SQLite
python scripts/import_alcampo.py --sqlite-path /ruta/a/alcampo_nutricion.db

# Especificar nombre de supermercado
python scripts/import_alcampo.py --supermarket "Alcampo"
```

#### Ejemplo Completo

```bash
# Verificar primero con dry-run
python scripts/import_alcampo.py --dry-run

# Si el dry-run se ve bien, ejecutar de verdad
python scripts/import_alcampo.py
```

---

### 2. `import_alcampo.sh` - Script Bash (más fácil)

Wrapper bash que facilita usar el script Python con opciones comunes.

#### Uso

```bash
# Hacer ejecutable (primera vez)
chmod +x scripts/import_alcampo.sh

# Ver preview de productos
./scripts/import_alcampo.sh --preview

# Dry run
./scripts/import_alcampo.sh --dry-run

# Importar de verdad
./scripts/import_alcampo.sh

# Cambiar tamaño de lote
./scripts/import_alcampo.sh --batch-size 200
```

---

### 3. `import_from_sqlite.py` - Importación Genérica

Script flexible para importar desde cualquier base de datos SQLite, siempre que especifiques el mapeo de columnas.

#### Uso

```bash
# Listar columnas disponibles
python scripts/import_from_sqlite.py \
    --sqlite-path /ruta/a/db.db \
    --supermarket "NombreSupermercado" \
    --product-table "products" \
    --list-columns

# Ver preview de datos
python scripts/import_from_sqlite.py \
    --sqlite-path /ruta/a/db.db \
    --supermarket "Mercadona" \
    --product-table "products" \
    --name-column "product_name" \
    --preview

# Importar con mapeo de columnas
python scripts/import_from_sqlite.py \
    --sqlite-path /ruta/a/db.db \
    --supermarket "Mercadona" \
    --product-table "products" \
    --name-column "product_name" \
    --calories-column "energy_kcal_100g" \
    --proteins-column "proteins_100g" \
    --fats-column "fat_100g" \
    --carbs-column "carbohydrates_100g" \
    --brand-column "brand" \
    --ean-column "code" \
    --image-column "image_url" \
    --dry-run  # Primero dry-run
```

#### Para Alcampo (usando script genérico)

```bash
python scripts/import_from_sqlite.py \
    --sqlite-path "../../ideas/openclaw3.manolog.es/alcampo_nutricion.db" \
    --supermarket "Alcampo" \
    --product-table "products" \
    --name-column "product_name" \
    --calories-column "energy_kcal_100g" \
    --proteins-column "proteins_100g" \
    --fats-column "fat_100g" \
    --carbs-column "carbohydrates_100g" \
    --brand-column "brand" \
    --ean-column "code" \
    --image-column "image_url"
```

---

## Flujo Recomendado

### Paso 1: Verificar Conexión a PostgreSQL

```bash
# Desde api_comercial, asegúrate que Docker está corriendo
docker compose up -d

# Verifica la salud de la API
curl http://localhost:8000/health
```

### Paso 2: Vista Previa (Dry Run)

```bash
# Con script Bash (más fácil)
./scripts/import_alcampo.sh --dry-run

# O con Python directamente
python scripts/import_alcampo.py --dry-run
```

**Output esperado:**
```
2024-01-26 10:15:23,123 - INFO - Read 2500 products from SQLite
2024-01-26 10:15:23,456 - INFO - Starting import of 2500 products...
...
============================================================
DRY RUN - IMPORT SUMMARY
============================================================
Total products read:         2500
Successfully imported:       2400
Already existed:                0
Skipped:                       100
Errors:                          0
============================================================
```

### Paso 3: Importar de Verdad

```bash
./scripts/import_alcampo.sh
```

**O sin dry-run:**
```bash
python scripts/import_alcampo.py
```

---

## Monitoreo del Progreso

### Ver logs en tiempo real

```bash
# En una terminal, ver logs de la API
docker compose logs -f api

# En otra terminal, ejecutar import
./scripts/import_alcampo.sh
```

### Consultar base de datos mientras se importa

```bash
# Conectar a PostgreSQL
docker compose exec postgres psql -U nutricion_user -d nutricion_db

# Ver cantidad de productos por supermercado
SELECT supermarket, COUNT(*) as total FROM commercial_products GROUP BY supermarket;

# Ver últimos productos importados
SELECT name, supermarket, created_at FROM commercial_products 
ORDER BY created_at DESC LIMIT 10;

# Ver productos de Alcampo
SELECT name, brand, calories_per_100g FROM commercial_products 
WHERE supermarket = 'Alcampo' LIMIT 5;
```

---

## Mapeo de Columnas Alcampo

| Campo PostgreSQL | Columna SQLite Alcampo |
|-----------------|----------------------|
| `ean_code` | `code` |
| `name` | `product_name` |
| `brand` | `brand` |
| `supermarket` | (fijo: "Alcampo") |
| `calories_per_100g` | `energy_kcal_100g` |
| `proteins_per_100g` | `proteins_100g` |
| `fats_per_100g` | `fat_100g` |
| `carbs_per_100g` | `carbohydrates_100g` |
| `image_url` | `image_url` |
| `name_embedding` | (generado automáticamente) |

---

## Troubleshooting

### Error: "PostgreSQL connection refused"

```bash
# Asegúrate que Docker está corriendo
docker compose ps

# Si no está corriendo
docker compose up -d

# Espera 10 segundos y vuelve a intentar
```

### Error: "SQLite database not found"

```bash
# Verifica la ruta correcta
ls -la ideas/openclaw3.manolog.es/alcampo_nutricion.db

# O proporciona ruta absoluta
python scripts/import_alcampo.py --sqlite-path /home/manolo/Documentos/000_LAB/nutricion/ideas/openclaw3.manolog.es/alcampo_nutricion.db
```

### El import es muy lento

```bash
# Aumentar batch size (menos commits a BD)
./scripts/import_alcampo.sh --batch-size 500
```

### Error: "sentence-transformers"

```bash
# Asegúrate que el container API está corriendo
docker compose up -d api

# O instala localmente
pip install sentence-transformers
```

---

## Variables de Entorno

Puedes establecer defaults en variables de entorno:

```bash
export SQLITE_PATH="../../ideas/openclaw3.manolog.es/alcampo_nutricion.db"
export SUPERMARKET="Alcampo"
export BATCH_SIZE=100

python scripts/import_alcampo.py
```

---

## Importar Otros Supermercados

El script genérico soporta cualquier supermercado. Primero, explora su base de datos:

```bash
# Listar tablas disponibles
sqlite3 /ruta/a/db.db ".tables"

# Ver estructura de tabla
sqlite3 /ruta/a/db.db ".schema products"

# Ver datos de ejemplo
sqlite3 /ruta/a/db.db "SELECT * FROM products LIMIT 1;"
```

Luego usa `import_from_sqlite.py` con el mapeo correcto de columnas.

---

## Performance

- **Velocidad típica:** 100-200 productos/segundo (depende de CPU)
- **Para 10,000 productos:** ~1 minuto
- **Para 100,000 productos:** ~10 minutos

**Para acelerar:**
- Aumentar `--batch-size` (menos commits)
- Reducir la BD usando WHERE en la query
- Usar hardware más potente

---

## Seguridad

- ✅ Los scripts validan entrada antes de usar en queries
- ✅ Usa prepared statements (SQLAlchemy previene SQL injection)
- ✅ Mode dry-run permite verificar antes de ejecutar
- ✅ Los productos existentes no se duplican

---

## Próximos Pasos

1. **Importar otros supermercados:** Mercadona, Carrefour, etc.
2. **Actualizar precios:** Crear script para actualizar prices_eur
3. **Sincronización automática:** Cron job o webhook desde scraper
4. **Deduplicación:** Identificar productos duplicados entre supermercados
5. **Categorización:** Asignar categorías automáticamente

---

## Soporte

Si tienes problemas:
1. Revisa los logs: `docker compose logs -f api`
2. Verifica conexión DB: `docker compose exec postgres psql -U nutricion_user`
3. Intenta con `--dry-run` primero
4. Usa `--list-columns` para explorar estructura

---

## 4. `generate_embeddings.py` - Generación de Embeddings

Script para generar embeddings de nombres usando sentence-transformers. Procesa ingredientes y productos comerciales que no tengan embeddings aún.

**Modelos Disponibles:**
- `all-MiniLM-L6-v2` (por defecto, 384 dimensiones, muy rápido)
- `all-mpnet-base-v2` (768 dimensiones, mejor calidad pero más lento)
- `all-roberta-large-v1` (1024 dimensiones, máxima calidad)

### Uso Básico

```bash
# Usar modelo y configuración por defecto
python scripts/generate_embeddings.py

# Especificar modelo diferente
python scripts/generate_embeddings.py --model all-mpnet-base-v2

# Cambiar tamaño de batch (para máquinas con menos RAM)
python scripts/generate_embeddings.py --batch-size 16

# Modo silencioso (sin información de progreso)
python scripts/generate_embeddings.py --quiet
```

### Ejemplos

```bash
# Generar embeddings con configuración recomendada
python scripts/generate_embeddings.py

# Usar modelo más preciso (más lento)
python scripts/generate_embeddings.py --model all-mpnet-base-v2 --batch-size 16

# Generar silenciosamente en background
python scripts/generate_embeddings.py --quiet &
```

### Qué Hace

1. **Busca** ingredientes y productos sin embeddings
2. **Genera** embeddings de sus nombres usando el modelo especificado
3. **Almacena** los embeddings en la BD de forma que sean usables para búsqueda semántica
4. **Reporta** progreso y estadísticas finales

### Performance

- **Velocidad típica:** 100-300 embeddings/segundo (depende del modelo)
- **Para 1,000 items:** ~5-10 segundos (all-MiniLM-L6-v2)
- **Para 10,000 items:** ~1 minuto (all-MiniLM-L6-v2)

**Recomendaciones:**
- Usar `all-MiniLM-L6-v2` para la mayoría de casos (mejor balance calidad/velocidad)
- Ejecutar después de importar productos con `import_alcampo.py`
- Puede ejecutarse múltiples veces sin duplicar embeddings (solo procesa sin embeddings)

