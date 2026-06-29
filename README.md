# Commercial Nutrition API

API FastAPI para gestionar ingredientes, productos comerciales de múltiples supermercados, y platos con cálculo automático de valores nutricionales mediante búsqueda semántica con pgvector.

## Características

- ✅ **FastAPI** con documentación automática (Swagger/OpenAPI)
- ✅ **PostgreSQL** con extensión **pgvector** para búsqueda semántica
- ✅ **SQLAlchemy 2.0** como ORM
- ✅ **Alembic** para migraciones automáticas
- ✅ **sentence-transformers** para embeddings locales
- ✅ **Docker Compose** con PostgreSQL + API
- ✅ **Endpoints en inglés** para ingredientes, productos comerciales y platos
- ✅ Cálculo automático de nutrientes por porción
- ✅ Métodos de cocción con factores de transformación nutricional
- ✅ Búsqueda semántica por nombre de ingredientes y productos

## Requisitos Previos

- Docker y Docker Compose
- Python 3.11+ (si ejecutas localmente)
- 4GB RAM mínimo (para sentence-transformers)

## Instalación Rápida

### 1. Clonar y configurar variables de entorno

```bash
cd api_comercial
cp .env.example .env
```

### 2. Ejecutar con Docker Compose

```bash
docker compose up --build
```

El API estará disponible en `http://localhost:8000`

### 3. Acceder a la documentación

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Admin Panel**: http://localhost:8000/panel 🔐

## 🔐 Panel de Administración

Acceso a un panel de administración con autenticación básica para monitorear y gestionar los datos de la API.

### Acceso Rápido al Admin

1. **URL:** `http://localhost:8000/panel`
2. **Usuario por defecto:** `admin`
3. **Contraseña por defecto:** `admin123`

### Dashboard Admin

El panel muestra:
- 📊 **Estadísticas generales** (ingredientes, productos, platos)
- 📦 **Desglose por categoría** de ingredientes
- 🛒 **Productos por supermercado** con porcentaje de embeddings
- 🍽️ **Platos registrados** con ingredientes y pasos
- 💾 **Estado de la base de datos**

### Configurar Credenciales

Edita tu archivo `.env`:

```bash
ADMIN_USERNAME=tu_usuario
ADMIN_PASSWORD=tu_contraseña_segura
SECRET_KEY=clave-secreta-larga-y-aleatoria
```

### Más Información

Ver [ADMIN_PANEL.md](ADMIN_PANEL.md) para documentación completa del panel de administración.

## Desarrollo Local

### 1. Crear entorno virtual

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar PostgreSQL (si no usas Docker)

```bash
# Instalar PostgreSQL con pgvector extension
# https://github.com/pgvector/pgvector
```

### 4. Ejecutar migraciones

```bash
alembic upgrade head
```

### 5. Iniciar la API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Importar Datos de Supermercados

El proyecto incluye scripts para importar productos de bases de datos SQLite a PostgreSQL.

### Importar Productos de Alcampo

```bash
# Ver opciones disponibles
python scripts/import_alcampo.py --help

# Dry run (simular sin guardar)
python scripts/import_alcampo.py --dry-run

# Importar de verdad
python scripts/import_alcampo.py

# O usando el script bash (más simple)
chmod +x scripts/import_alcampo.sh
./scripts/import_alcampo.sh --dry-run
./scripts/import_alcampo.sh
```

### Importar Productos de Otros Supermercados

```bash
# Script genérico con mapeo de columnas personalizadas
python scripts/import_from_sqlite.py \
    --sqlite-path "/ruta/a/db.db" \
    --supermarket "NombreSupermercado" \
    --product-table "products" \
    --name-column "nombre_producto" \
    --calories-column "calorias_100g" \
    --proteins-column "proteinas_100g" \
    --fats-column "grasas_100g" \
    --carbs-column "carbohidratos_100g" \
    --brand-column "marca" \
    --ean-column "codigo_ean" \
    --dry-run
```

**Documentación completa:** Ver [scripts/README.md](scripts/README.md)

## Estructura del Proyecto

```
api_comercial/
├── app/
│   ├── models/           # Modelos SQLAlchemy
│   │   ├── ingredient.py
│   │   ├── dish.py
│   │   ├── commercial_product.py
│   │   ├── dish_ingredient.py
│   │   └── dish_step.py
│   ├── schemas/          # Esquemas Pydantic
│   │   ├── ingredient.py
│   │   ├── dish.py
│   │   └── commercial_product.py
│   ├── routers/          # Endpoints FastAPI
│   │   ├── ingredients.py
│   │   ├── dishes.py
│   │   └── commercial_products.py
│   ├── services/         # Lógica de negocio
│   │   ├── embedding_service.py
│   │   └── nutrition_service.py
│   ├── config.py         # Configuración
│   ├── database.py       # Setup de DB
│   └── main.py           # Aplicación principal
├── alembic/              # Migraciones
│   └── versions/
├── scripts/              # Scripts de utilidad
│   ├── import_alcampo.py # Importar Alcampo
│   ├── import_alcampo.sh # Wrapper bash
│   ├── import_from_sqlite.py # Importación genérica
│   └── README.md         # Documentación scripts
├── tests/                # Tests
├── Dockerfile            # Imagen Docker
├── docker-compose.yml    # Docker Compose para orquestación
├── requirements.txt      # Dependencias Python
└── README.md            # Este archivo
```

## API Endpoints

### Ingredients (Ingredientes)

```bash
# Crear ingrediente
POST /api/v1/ingredients
Body: {
  "name": "Pechuga de pollo",
  "calories_per_100g": 165,
  "proteins_per_100g": 31,
  "fats_per_100g": 3.6,
  "carbs_per_100g": 0,
  "category": "proteína"
}

# Listar ingredientes
GET /api/v1/ingredients?limit=50&category=proteína

# Obtener ingrediente
GET /api/v1/ingredients/{id}

# Actualizar ingrediente
PUT /api/v1/ingredients/{id}

# Eliminar ingrediente
DELETE /api/v1/ingredients/{id}

# Búsqueda semántica
POST /api/v1/ingredients/search-semantic
Body: {
  "query": "pollo",
  "limit": 10,
  "threshold": 0.5
}
```

### Commercial Products (Productos Comerciales)

```bash
# Crear producto
POST /api/v1/commercial-products
Body: {
  "name": "Pechuga de Pollo Campero",
  "brand": "Montesano",
  "supermarket": "Mercadona",
  "category": "Carnes",
  "price_eur": 5.99,
  "calories_per_100g": 160,
  "proteins_per_100g": 30,
  "fats_per_100g": 4,
  "carbs_per_100g": 0
}

# Listar productos
GET /api/v1/commercial-products?supermarket=Mercadona&limit=50

# Listar supermercados disponibles
GET /api/v1/commercial-products/supermarkets/list

# Búsqueda semántica
POST /api/v1/commercial-products/search-semantic?supermarket=Mercadona
Body: {
  "query": "pollo fresco",
  "limit": 5
}
```

### Dishes (Platos)

```bash
# Crear plato
POST /api/v1/dishes
Body: {
  "name": "Pechuga de Pollo al Horno",
  "description": "Pechuga jugosa cocinada en horno",
  "servings_base": 2,
  "difficulty": "fácil",
  "dish_type": "main",
  "season": "verano",
  "prep_time_minutes": 10,
  "cook_time_minutes": 25,
  "ingredients": [
    {
      "ingredient_id": 1,
      "quantity": 400,
      "unit": "g",
      "cooking_method": "baked"
    }
  ],
  "steps": [
    {
      "step_order": 1,
      "instruction": "Sazonar la pechuga",
      "time_minutes": 5,
      "cooking_type": "traditional"
    },
    {
      "step_order": 2,
      "instruction": "Hornear a 180°C",
      "time_minutes": 25,
      "cooking_type": "traditional"
    }
  ]
}

# Listar platos
GET /api/v1/dishes?dish_type=main&season=verano&limit=50

# Obtener plato completo
GET /api/v1/dishes/{id}

# Obtener nutrientes del plato
GET /api/v1/dishes/{id}/nutrition

# Recalcular nutrientes
POST /api/v1/dishes/{id}/recalculate-nutrition

# Actualizar plato
PUT /api/v1/dishes/{id}

# Eliminar plato
DELETE /api/v1/dishes/{id}
```

## Métodos de Cocción y Factores Nutricionales

Los métodos de cocción aplican multiplicadores a los nutrientes:

| Método | Calorías | Proteína | Grasas | Carbohidratos |
|--------|----------|----------|--------|---------------|
| raw | 1.00 | 1.00 | 1.00 | 1.00 |
| boiled | 1.00 | 0.95 | 1.00 | 0.95 |
| fried | 1.35 | 1.05 | 1.50 | 1.05 |
| baked | 0.95 | 1.00 | 0.80 | 1.00 |
| steamed | 1.00 | 1.00 | 1.00 | 1.00 |
| grilled | 0.98 | 1.00 | 1.10 | 1.00 |

## Búsqueda Semántica

Utiliza **sentence-transformers** (modelo `all-MiniLM-L6-v2`) para generar embeddings de 384 dimensiones. Estos se almacenan en PostgreSQL con pgvector para búsqueda rápida por similitud de coseno.

**Ejemplo:**
```bash
POST /api/v1/ingredients/search-semantic
{
  "query": "pechuga",
  "limit": 5,
  "threshold": 0.5
}
```

Retorna ingredientes cuyo nombre tenga similitud ≥ 0.5 con "pechuga".

## Variables de Entorno (.env)

```env
# Database
DB_USER=nutricion_user
DB_PASSWORD=nutricion_password_123
DB_HOST=postgres
DB_PORT=5432
DB_NAME=nutricion_db

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# Embeddings
EMBEDDING_MODEL=all-MiniLM-L6-v2
BATCH_SIZE=32
```

## Ejemplo Completo: Crear Plato y Obtener Nutrientes

### Paso 1: Crear ingrediente

```bash
curl -X POST http://localhost:8000/api/v1/ingredients \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Arroz blanco",
    "calories_per_100g": 130,
    "proteins_per_100g": 2.7,
    "fats_per_100g": 0.3,
    "carbs_per_100g": 28,
    "category": "cereales"
  }'
```

### Paso 2: Crear plato

```bash
curl -X POST http://localhost:8000/api/v1/dishes \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Arroz Blanco Cocido",
    "servings_base": 4,
    "difficulty": "fácil",
    "dish_type": "main",
    "season": "verano",
    "prep_time_minutes": 5,
    "cook_time_minutes": 20,
    "ingredients": [
      {
        "ingredient_id": 1,
        "quantity": 200,
        "unit": "g",
        "cooking_method": "boiled"
      }
    ],
    "steps": [
      {
        "step_order": 1,
        "instruction": "Hervir agua con sal",
        "time_minutes": 5,
        "cooking_type": "traditional"
      },
      {
        "step_order": 2,
        "instruction": "Añadir arroz y cocinar 18 minutos",
        "time_minutes": 18,
        "cooking_type": "traditional"
      }
    ]
  }'
```

### Paso 3: Obtener nutrientes

```bash
curl http://localhost:8000/api/v1/dishes/1/nutrition
```

**Respuesta:**
```json
{
  "dish_id": 1,
  "dish_name": "Arroz Blanco Cocido",
  "servings_base": 4,
  "total_calories": 252.4,
  "total_proteins": 5.24,
  "total_fats": 0.58,
  "total_carbs": 54.4,
  "calories_per_serving": 63.1,
  "proteins_per_serving": 1.31,
  "fats_per_serving": 0.15,
  "carbs_per_serving": 13.6
}
```

## Testing

```bash
# Ejecutar tests
pytest tests/

# Con cobertura
pytest --cov=app tests/
```

## Troubleshooting

### Error: "pgvector extension not available"
- Asegúrate de que usas la imagen `pgvector/pgvector:pg15-latest` en Docker

### Error: "sentence-transformers download timeout"
- La primera ejecución descarga el modelo (~100MB)
- Aumenta timeout: `docker compose up --timeout 120`

### Base de datos vacía después de `docker compose up`
- Las migraciones se ejecutan automáticamente
- Si fallan, ejecuta manualmente:
  ```bash
  docker compose exec api alembic upgrade head
  ```

## Roadmap

- [ ] Autenticación JWT
- [ ] Soporte para múltiples idiomas en búsqueda
- [ ] Cálculo de alérgenos
- [ ] Sincronización con APIs de supermercados reales
- [ ] GraphQL endpoint
- [ ] Caché Redis para búsquedas frecuentes

## Licencia

MIT

## Contacto

Para preguntas o sugerencias, abre un issue en el repositorio.
