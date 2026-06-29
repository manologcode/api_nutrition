# API de Búsqueda Semántica - Ingredients Initials

## Descripción General

El nuevo router `/api/v1/ingredients-initials` proporciona endpoints CRUD completos para la tabla `ingredients_initials`, con un enfoque especial en **búsqueda semántica** usando embeddings locales generados por `LocalEmbeddingService`.

## Características

✅ **Búsqueda Semántica**: Encuentra ingredientes similares basado en significado, no solo palabras clave  
✅ **Embeddings Locales**: Sin dependencias de APIs externas (jina-embeddings-v2-base-es)  
✅ **pgvector Integration**: Búsqueda eficiente usando la distancia coseno  
✅ **Estadísticas**: Análisis de resultados de búsqueda  
✅ **Filtrado**: Por categoría, origen, y umbral de similitud

## Endpoints

### 1. Búsqueda Semántica (Principal)

**POST** `/api/v1/ingredients-initials/search/semantic`

Realiza una búsqueda semántica en todos los ingredientes.

#### Request Body
```json
{
  "query": "Pollo fresco",
  "limit": 10,
  "min_similarity": 0.5
}
```

| Campo | Tipo | Default | Descripción |
|---|---|---|---|
| `query` | string | - | Texto a buscar (1-255 caracteres) |
| `limit` | integer | 10 | Máximo de resultados (1-100) |
| `min_similarity` | float | 0.5 | Similitud mínima (0.0-1.0) |

#### Response
```json
{
  "query": "Pollo fresco",
  "results_count": 3,
  "total_available": 5,
  "results": [
    {
      "id": 145,
      "name": "Pollo, pechuga, a la parrilla",
      "category": "Cárnicos y derivados",
      "calories_per_100g": 165.0,
      "proteins_per_100g": 31.0,
      "fats_per_100g": 3.6,
      "carbs_per_100g": 0.0,
      "fiber_per_100g": null,
      "unit": "g",
      "origin": "BEDCA",
      "code_origin": "145",
      "created_at": "2026-06-28T10:30:00",
      "similarity": 0.92
    },
    {
      "id": 146,
      "name": "Pollo, muslo, cocido",
      "category": "Cárnicos y derivados",
      "calories_per_100g": 209.0,
      "proteins_per_100g": 27.3,
      "fats_per_100g": 10.3,
      "carbs_per_100g": 0.0,
      "fiber_per_100g": null,
      "unit": "g",
      "origin": "BEDCA",
      "code_origin": "146",
      "created_at": "2026-06-28T10:30:00",
      "similarity": 0.88
    }
  ]
}
```

#### Status Codes
| Código | Descripción |
|---|---|
| 200 | Búsqueda exitosa |
| 400 | Query vacío o inválido |
| 500 | Error generando embedding |

---

### 2. Estadísticas de Búsqueda

**GET** `/api/v1/ingredients-initials/search/stats?query=Tomate`

Obtiene estadísticas de similitud para una búsqueda sin retornar resultados completos.

#### Query Parameters
| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `query` | string | ✅ | Texto a analizar |

#### Response
```json
{
  "query": "Tomate",
  "embedding_dimension": 768,
  "total_ingredients": 950,
  "results_found": 234,
  "avg_similarity": 0.62,
  "max_similarity": 0.95,
  "min_similarity": 0.02,
  "processing_time_ms": 145.32
}
```

---

### 3. Categorías Disponibles

**GET** `/api/v1/ingredients-initials/search/categories`

Lista todas las categorías de ingredientes disponibles con conteos.

#### Response
```json
{
  "categories": [
    {
      "name": "Cárnicos y derivados",
      "count": 89
    },
    {
      "name": "Lácteos y derivados",
      "count": 67
    },
    {
      "name": "Cereales y derivados",
      "count": 145
    }
  ],
  "total_categories": 13
}
```

---

### 4. CRUD Básico

#### Crear Ingrediente

**POST** `/api/v1/ingredients-initials`

```json
{
  "name": "Tomate rojo fresco",
  "calories_per_100g": 18.0,
  "proteins_per_100g": 0.9,
  "fats_per_100g": 0.2,
  "carbs_per_100g": 3.9,
  "fiber_per_100g": 1.2,
  "category": "Frutas y verduras",
  "unit": "g",
  "origin": "Manual",
  "code_origin": "TOM001"
}
```

#### Listar Ingredientes

**GET** `/api/v1/ingredients-initials?skip=0&limit=50&category=Cárnicos&origin=BEDCA`

#### Obtener Ingrediente

**GET** `/api/v1/ingredients-initials/{ingredient_id}`

#### Actualizar Ingrediente

**PUT** `/api/v1/ingredients-initials/{ingredient_id}`

(Solo actualiza campos que se envíen)

#### Eliminar Ingrediente

**DELETE** `/api/v1/ingredients-initials/{ingredient_id}`

---

## Ejemplos de Uso

### Python (requests)

```python
import requests

# Búsqueda semántica
response = requests.post(
    "http://localhost:8000/api/v1/ingredients-initials/search/semantic",
    json={
        "query": "Carne de pollo",
        "limit": 5,
        "min_similarity": 0.6
    }
)

results = response.json()
print(f"Encontrados {results['results_count']} ingredientes similares:")
for item in results['results']:
    print(f"  - {item['name']}: {item['similarity']:.2%} similitud")
```

### cURL

```bash
# Búsqueda semántica
curl -X POST "http://localhost:8000/api/v1/ingredients-initials/search/semantic" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Arroz blanco",
    "limit": 10,
    "min_similarity": 0.5
  }'

# Estadísticas
curl "http://localhost:8000/api/v1/ingredients-initials/search/stats?query=Verdura"

# Categorías
curl "http://localhost:8000/api/v1/ingredients-initials/search/categories"

# Listar con filtros
curl "http://localhost:8000/api/v1/ingredients-initials?category=Cárnicos&limit=20"
```

### JavaScript (fetch)

```javascript
// Búsqueda semántica
async function searchIngredients(query) {
  const response = await fetch(
    '/api/v1/ingredients-initials/search/semantic',
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        query: query,
        limit: 10,
        min_similarity: 0.5
      })
    }
  );
  
  const data = await response.json();
  console.log(`Encontrados: ${data.results_count}`);
  data.results.forEach(item => {
    console.log(`${item.name}: ${(item.similarity * 100).toFixed(0)}%`);
  });
}

searchIngredients('Pescado fresco');
```

---

## Detalles Técnicos

### Algoritmo de Búsqueda

1. **Generación de Embedding**: El query se convierte a un vector 768D usando jina-embeddings-v2-base-es
2. **Búsqueda en pgvector**: Usa el operador `<=>` (distancia coseno) para encontrar ingredientes similares
3. **Filtrado**: Ordena por distancia (descendente) y aplica umbral de similitud
4. **Normalización**: Convierte distancia a similitud: `similitud = 1 - distancia`

### Complejidad

| Operación | Complejidad | Tiempo |
|---|---|---|
| Generar embedding | O(n) | ~50ms |
| Búsqueda pgvector (950 items) | O(n log n) con índice | ~100-200ms |
| Total por búsqueda | - | ~150-250ms |

### Campos de Respuesta

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | integer | ID único del ingrediente |
| `name` | string | Nombre del ingrediente |
| `category` | string | Categoría BEDCA |
| `calories_per_100g` | float | kcal por 100g |
| `proteins_per_100g` | float | Proteínas g/100g |
| `fats_per_100g` | float | Grasas g/100g |
| `carbs_per_100g` | float | Carbohidratos g/100g |
| `fiber_per_100g` | float | Fibra g/100g |
| `unit` | string | Unidad (siempre "g") |
| `origin` | string | Fuente (e.g., "BEDCA") |
| `code_origin` | string | Código en base original |
| `created_at` | datetime | Timestamp de creación |
| `similarity` | float | Score 0-1 (solo búsqueda semántica) |

---

## Casos de Uso

### 1. Búsqueda de Alternativas Nutricionales
```json
{
  "query": "Pollo bajo en grasa",
  "limit": 5,
  "min_similarity": 0.7
}
```
Encuentra alternativas saludables de carnes magras.

### 2. Búsqueda de Equivalentes
```json
{
  "query": "Arroz integral",
  "limit": 5,
  "min_similarity": 0.6
}
```
Encuentra granos similares (arroz blanco, quinoa, etc.)

### 3. Análisis de Similitud
```json
{
  "query": "Leche descremada",
  "limit": 3,
  "min_similarity": 0.5
}
```
Encuentra productos lácteos similares.

### 4. Verificación de Disponibilidad
```
GET /api/v1/ingredients-initials/search/stats?query=Salmón
```
Verifica cuántos resultados similares hay disponibles.

---

## Optimizaciones Recomendadas

### 1. Cache de Búsquedas Frecuentes
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_search(query):
    return semantic_search(query)
```

### 2. Precalcular Embeddings Populares
```python
popular_queries = ["Pollo", "Arroz", "Tomate", ...]
for q in popular_queries:
    cache[q] = embedding_service.generate_embedding(q)
```

### 3. Ajustar min_similarity según Contexto
- Búsqueda general: `0.5` (más resultados)
- Búsqueda específica: `0.7` (más precisión)
- Búsqueda estricta: `0.85` (alta precisión)

---

## Troubleshooting

### Error: "Failed to generate embedding"
```
Causa: Modelo no descargado o memoria insuficiente
Solución: Asegurar que LocalEmbeddingService se inicializó correctamente
```

### Error: "Database connection failed"
```
Causa: PostgreSQL no disponible
Solución: Verificar DATABASE_URL en .env
```

### Búsqueda muy lenta
```
Causa: Sin índice pgvector en name_embedding
Solución: Ejecutar: CREATE INDEX ON ingredients_initials USING ivfflat (name_embedding)
```

### Resultados irrelevantes
```
Causa: min_similarity muy baja
Solución: Aumentar a 0.6 o 0.7 para más precisión
```

---

## Referencias

- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [Jina AI Embeddings](https://jina.ai/embeddings/)
- [LocalEmbeddingService](./LOCAL_EMBEDDING_SERVICE.md)
- [BEDCA Database](https://www.aesan.gob.es/AECOSAN/web/nutricion/detalle/aecosan_bedca.html)
