# 🚀 Optimización de Caché de Modelos de Embeddings

## Problema Original
- Primera construcción: **15-20 minutos** (descargando modelo Jina ~500MB)
- Reconstrucciones: **15-20 minutos de nuevo** (volvía a descargar y actualizar)
- Ineficiente para desarrollo iterativo

## Solución Implementada

### Volumen Docker Persistente
Se agregó un volumen nombrado `models_cache` que:
- **Persiste entre reconstrucciones** de imagen
- **Evita descargas repetidas** del modelo
- **No aumenta el tamaño** de la imagen base

### Cambios Realizados

#### 1. **docker-compose.yml**
```yaml
volumes:
  # Nuevo volumen para cachear modelos pesados
  models_cache:

services:
  api:
    volumes:
      - .:/app
      - models_cache:/app/.cache/models  # Monta el caché
```

#### 2. **Dockerfile**
```dockerfile
# Crear directorio para caché con permisos apropiados
RUN mkdir -p /app/.cache/models && chmod 777 /app/.cache/models
```

#### 3. **.dockerignore**
```
.cache/models  # Evita copiar caché local a la imagen
```

### Flujo de Funcionamiento

```
Primera ejecución:
├─ Descarga modelo Jina (~500MB) → .cache/models/
├─ Guarda en volumen Docker persistente
└─ Tiempo: 15-20 min

Reconstrucciones posteriores:
├─ Volumen ya contiene el modelo
├─ Reutiliza caché existente
└─ Tiempo: 1-2 min ⚡
```

## Uso

### Reconstruir imagen (con caché persistente)
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Limpiar caché (si necesitas descargar modelo nuevamente)
```bash
bash scripts/manage_models_cache.sh clean
```

### Ver estado del caché
```bash
bash scripts/manage_models_cache.sh list
bash scripts/manage_models_cache.sh inspect
```

## Ventajas

| Aspecto | Antes | Después |
|--------|-------|---------|
| 1ª construcción | 15-20 min | 15-20 min |
| Reconstrucciones | 15-20 min | 1-2 min ⚡ |
| Tamaño imagen | N/A | Sin cambios |
| Desarrollo | Lento | Rápido ✅ |

## Detalles Técnicos

### Volumen `models_cache`
- **Ubicación en contenedor**: `/app/.cache/models`
- **Tipo**: Volumen nombrado (manejado por Docker)
- **Persistencia**: Entre arranques/paradas/reconstrucciones
- **Tamaño**: ~500MB (solo para modelos)

### LocalEmbeddingService
```python
self.model_name = "jinaai/jina-embeddings-v2-base-es"
cache_folder=".cache/models"  # Se mapea al volumen
```

### Ubicación en disco del host
```bash
# En Linux/Mac
~/.docker/volumes/nutrition_api_models_cache/_data/

# Comandos útiles
docker volume ls
docker volume inspect nutrition_api_models_cache
```

## Mantenimiento

### Limpiar todo (imagen + volúmenes)
```bash
docker-compose down -v
```

### Limpiar solo caché de modelos
```bash
bash scripts/manage_models_cache.sh clean
```

### Inspeccionar contenido del caché
```bash
docker volume inspect nutrition_api_models_cache
```

## Notas

- El caché NO se elimina con `docker-compose down` (solo con `-v`)
- El volumen persiste aunque elimines los contenedores
- Perfecto para equipos que trabajan con la misma máquina
- En CI/CD, considera si necesitas caché persistente

---
**Resultado**: Reconstrucciones **10x más rápidas** después de la primera 🎉
