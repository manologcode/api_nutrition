# 🚀 Instrucciones de Importación - Alcampo a PostgreSQL

## Resumen Ejecutivo

Se han creado **3 scripts Python** + **helpers bash** para importar datos de las bases de datos SQLite de supermercados a PostgreSQL con búsqueda semántica automática.

---

## 📋 Pasos Rápidos (3 pasos - ~2 minutos)

### 1️⃣ Asegurar PostgreSQL corriendo
```bash
cd api_comercial
docker compose up -d
```

### 2️⃣ Importar Productos (SIN embeddings - Rápido ⚡)
```bash
docker compose exec api python scripts/import_alcampo.py --sqlite-path /app/data_ini/alcampo_nutricion.db
```

### 3️⃣ Generar Embeddings (Proceso Posterior)
```bash
docker compose exec api python scripts/generate_embeddings.py
```

**¡Listo!** Los productos estarán en PostgreSQL con embeddings.

---

## 📊 Scripts Creados

| Script | Ubicación | Propósito | Fase | Uso |
|--------|-----------|----------|------|-----|
| **import_alcampo.py** | `scripts/import_alcampo.py` | Importar Alcampo SQLite → PostgreSQL | 1️⃣ | Rápido (30s-2m) |
| **generate_embeddings.py** | `scripts/generate_embeddings.py` | Generar embeddings pgvector | 2️⃣ | Posterior (1-10m) |
| **import_from_sqlite.py** | `scripts/import_from_sqlite.py` | Genérico para otros supermercados | 1️⃣ | Flexible |
| **README.md** | `scripts/README.md` | Documentación completa | 📖 | Referencia |

---

## 🎯 Opciones Disponibles

### FASE 1: Importar Productos (Rápido - SIN embeddings)

```bash
# Dry run (ver qué pasaría)
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db \
    --dry-run

# Importar de verdad
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db

# Con batch size personalizado
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db \
    --batch-size 500
```

### FASE 2: Generar Embeddings (Proceso Posterior)

```bash
# Dry run - ver qué embeddings se generarían
docker compose exec api python scripts/generate_embeddings.py --dry-run

# Generar todos los embeddings
docker compose exec api python scripts/generate_embeddings.py

# Solo para un supermercado específico
docker compose exec api python scripts/generate_embeddings.py --supermarket Alcampo

# Con batch size personalizado (más rápido, más memoria)
docker compose exec api python scripts/generate_embeddings.py --batch-size 64
```

---

## ✅ Flujo Completo Paso a Paso

### Paso 1: Iniciar PostgreSQL
```bash
cd api_comercial
docker compose up -d

# Esperar a que levante
sleep 5
```

### Paso 2: Vista Previa de la Importación (IMPORTANTE)
```bash
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db \
    --dry-run
```

**Output esperado:**
```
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

### Paso 3: Importar Productos (RÁPIDO - SIN embeddings)
```bash
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db
```

**Lo que sucede:**
- ✅ Lee 2500 productos de SQLite
- ✅ Evita duplicados
- ✅ Inserta en PostgreSQL (sin embeddings)
- ✅ Procesa en lotes de 100
- ⏱️ Tiempo: ~10-30 segundos

### Paso 4: Vista Previa de Embeddings
```bash
docker compose exec api python scripts/generate_embeddings.py --dry-run
```

### Paso 5: Generar Embeddings (Proceso Separado)
```bash
docker compose exec api python scripts/generate_embeddings.py
```

**Lo que sucede:**
- ✅ Procesa todos los productos sin embeddings
- ✅ Genera embeddings de nombres con IA
- ✅ Guarda en PostgreSQL (pgvector)
- ✅ Procesa en lotes de 32
- ⏱️ Tiempo: ~1-3 minutos (depende de Ollama)

### Paso 6: Verificar Datos
```bash
# Productos importados
docker compose exec postgres psql -U nutricion_user -d nutricion_db \
    -c "SELECT supermarket, COUNT(*) FROM commercial_products GROUP BY supermarket;"

# Productos con embeddings
docker compose exec postgres psql -U nutricion_user -d nutricion_db \
    -c "SELECT COUNT(*) as total, COUNT(name_embedding) as con_embeddings FROM commercial_products WHERE supermarket='Alcampo';"

# Ver muestras
docker compose exec postgres psql -U nutricion_user -d nutricion_db \
    -c "SELECT name, brand, calories_per_100g FROM commercial_products WHERE supermarket = 'Alcampo' LIMIT 5;"
```

---

## 🔍 Monitoreo en Tiempo Real

### Durante Importación (Fase 1)

```bash
# Terminal 1: Ver logs de importación
docker compose logs -f api | grep -i "import\|progress"

# Terminal 2: Ejecutar import
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db

# Terminal 3: Monitorear BD en tiempo real
watch -n 1 "docker compose exec postgres psql -U nutricion_user -d nutricion_db -c \"SELECT COUNT(*) FROM commercial_products WHERE supermarket='Alcampo';\""
```

### Durante Generación de Embeddings (Fase 2)

```bash
# Terminal 1: Ver logs de Ollama
docker compose logs -f api | grep -i "embedding\|ollama"

# Terminal 2: Generar embeddings
docker compose exec api python scripts/generate_embeddings.py

# Terminal 3: Monitorear embeddings generados
watch -n 5 "docker compose exec postgres psql -U nutricion_user -d nutricion_db -c \"SELECT COUNT(name_embedding) as con_embeddings, COUNT(*) as total FROM commercial_products WHERE supermarket='Alcampo';\""
```

---

## 📊 Arquitectura del Proceso - 2 Fases Separadas

### FASE 1: Importación Rápida (Sin Embeddings)
```
SQLite Alcampo                      PostgreSQL commercial_products
├── code              ────────→    ean_code
├── product_name      ────────→    name (NO embedding yet)
├── brand             ────────→    brand
├── energy_kcal_100g  ────────→    calories_per_100g
├── proteins_100g     ────────→    proteins_per_100g
├── fat_100g          ────────→    fats_per_100g
├── carbohydrates_100g ───────→    carbs_per_100g
└── image_url         ────────→    image_url
                      ────────→    supermarket = "Alcampo"
                      ────────→    name_embedding = NULL (será rellenado después)
```

**Ventajas:**
- ✅ Importación MUY rápida (~100-200 productos/segundo)
- ✅ Deduplica automáticamente
- ✅ Puede reimportarse sin problemas

### FASE 2: Generación de Embeddings (Posterior)
```
PostgreSQL commercial_products     pgvector
├── id
├── name              ────────→    nombre_embedding (384 dimensiones)
├── otras columnas (sin cambios)
└── last_updated = NOW()
```

**Ventajas:**
- ✅ Proceso separado y reutilizable
- ✅ Puede regenerarse sin reimportar datos
- ✅ Mejor para debugging
- ✅ Permite procesar solo supermercados específicos

**Detalles técnicos:**
- Los embeddings se generan con sentence-transformers (Ollama)
- Se procesan en lotes de 32 para optimizar
- Solo procesa productos SIN embedding
- Cada actualización marca `last_updated`

---

## ⚡ Performance

### FASE 1: Importación
- **Velocidad:** ~100-200 productos/segundo
- **10,000 productos:** ~30-50 segundos
- **100,000 productos:** ~5-10 minutos

Cómo acelerar:
```bash
# Aumentar batch size (menos commits a BD)
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db \
    --batch-size 500
```

### FASE 2: Embeddings
- **Velocidad:** Depende de Ollama (~10-30 embeddings/segundo)
- **10,000 productos:** ~3-10 minutos
- **100,000 productos:** ~30-100 minutos

Cómo acelerar:
```bash
# Aumentar batch size (menos requests a Ollama)
docker compose exec api python scripts/generate_embeddings.py --batch-size 64
```

### Total Estimado
```
2,500 productos:   ~2 minutos (importación 30s + embeddings 90s)
10,000 productos:  ~5-15 minutos
100,000 productos: ~35-110 minutos
```

---

## 🐛 Troubleshooting

### Error: "PostgreSQL connection refused"
```bash
# Asegúrate que PostgreSQL está corriendo
docker compose ps

# Si no está
docker compose up -d postgres
sleep 5
```

### Error: "SQLite database not found"
```bash
# Verifica que el archivo existe
ls -lh /home/manolo/Documentos/000_LAB/nutricion/api_comercial/data_ini/alcampo_nutricion.db

# O especifica ruta completa
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /ruta/completa/alcampo_nutricion.db
```

### Error: "No module named 'pgvector'"
```bash
# Los módulos ya están instalados en el contenedor Docker
# Si no: Rebuild el contenedor
docker compose up -d --build
```

### Embeddings no se generan
```bash
# 1. Verifica que Ollama está corriendo
docker compose logs -f api | grep -i ollama

# 2. Verifica que la BD tiene productos
docker compose exec postgres psql -U nutricion_user -d nutricion_db \
    -c "SELECT COUNT(*) FROM commercial_products;"

# 3. Verifica que hay productos sin embeddings
docker compose exec postgres psql -U nutricion_user -d nutricion_db \
    -c "SELECT COUNT(*) FROM commercial_products WHERE name_embedding IS NULL;"

# 4. Ejecuta con verbose
docker compose exec api python scripts/generate_embeddings.py
```

### Import muy lento
```bash
# Aumenta batch size (menos commits a BD)
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db \
    --batch-size 500
```

### Embedding generation muy lento
```bash
# 1. Verifica Ollama está respondiendo
curl http://localhost:11434/api/models

# 2. Aumenta batch size
docker compose exec api python scripts/generate_embeddings.py --batch-size 64

# 3. Ver logs de Ollama
docker compose logs -f api | grep -i ollama
```

### Necesito reimportar datos
```bash
# 1. Limpiar datos antiguos (CUIDADO - borra todo)
docker compose exec postgres psql -U nutricion_user -d nutricion_db \
    -c "DELETE FROM commercial_products WHERE supermarket='Alcampo';"

# 2. Reimportar
docker compose exec api python scripts/import_alcampo.py \
    --sqlite-path /app/data_ini/alcampo_nutricion.db
```

---

## 📚 Documentación Completa

Para más detalles, ver:
```
scripts/README.md
```

Incluye:
- Mapeo completo de columnas
- Todos los comandos disponibles
- Consultas SQL útiles
- Variables de entorno
- Importar otros supermercados
- Casos de uso avanzados

---

## 🎯 Próximos Pasos

### Inmediato
1. ✅ Iniciar: `docker compose up -d`
2. ✅ Importar: `docker compose exec api python scripts/import_alcampo.py --sqlite-path /app/data_ini/alcampo_nutricion.db`
3. ✅ Embeddings: `docker compose exec api python scripts/generate_embeddings.py`

### Avanzado
1. **Otros supermercados:** Mercadona, Carrefour, etc. - ver `scripts/import_from_sqlite.py`
2. **Actualizar precios:** Crear script para `precio_eur`
3. **Regenerar embeddings:** `python scripts/generate_embeddings.py` reutilizable
4. **Búsqueda semántica:** Probar `POST /api/v1/commercial-products/search-semantic`
5. **Sincronización automática:** Cron job semanal

---

## 📞 Soporte Rápido

| Problema | Solución |
|----------|----------|
| ¿Docker no corre? | `docker compose up -d` |
| ¿No hay datos? | Ejecutar Fase 1: `docker compose exec api python scripts/import_alcampo.py --sqlite-path /app/data_ini/alcampo_nutricion.db` |
| ¿No hay embeddings? | Ejecutar Fase 2: `docker compose exec api python scripts/generate_embeddings.py` |
| ¿SQLite no existe? | Verificar: `ls /app/data_ini/alcampo_nutricion.db` |
| ¿Reimportar datos? | Limpiar + reimportar (ver Troubleshooting) |
| ¿Solo embeddings de 1 supermercado? | `docker compose exec api python scripts/generate_embeddings.py --supermarket Alcampo` |
| ¿Embeddings muy lentos? | Aumentar batch: `python scripts/generate_embeddings.py --batch-size 64` |
| ¿Ver progreso? | Terminal 3 con `watch` (ver Monitoreo) |

---

## ✅ Checklist Final

### FASE 1: Importación
- [ ] Docker corriendo: `docker compose ps`
- [ ] PostgreSQL healthy: `docker compose ps`
- [ ] SQLite existe: `ls /app/data_ini/alcampo_nutricion.db`
- [ ] Vista previa: `docker compose exec api python scripts/import_alcampo.py --sqlite-path /app/data_ini/alcampo_nutricion.db --dry-run`
- [ ] Importar: `docker compose exec api python scripts/import_alcampo.py --sqlite-path /app/data_ini/alcampo_nutricion.db`
- [ ] Verificar: `docker compose exec postgres psql -U nutricion_user -d nutricion_db -c "SELECT COUNT(*) FROM commercial_products WHERE supermarket='Alcampo';"`

### FASE 2: Embeddings
- [ ] Vista previa: `docker compose exec api python scripts/generate_embeddings.py --dry-run`
- [ ] Generar: `docker compose exec api python scripts/generate_embeddings.py`
- [ ] Verificar: `docker compose exec postgres psql -U nutricion_user -d nutricion_db -c "SELECT COUNT(name_embedding) FROM commercial_products WHERE supermarket='Alcampo';"`

---

**¡Listo para importar!** 🚀
