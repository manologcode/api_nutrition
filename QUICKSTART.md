# INSTRUCCIONES PARA INICIAR EL PROYECTO

## 🎯 Resumen

Se ha creado un nuevo proyecto **API Comercial** completamente funcional con:
- ✅ FastAPI + Python 3.11
- ✅ PostgreSQL 15 + pgvector (búsqueda semántica)
- ✅ SQLAlchemy 2.0 + Alembic (migraciones)
- ✅ Embeddings locales (sentence-transformers)
- ✅ Docker + Docker Compose
- ✅ Endpoints en inglés
- ✅ Tests básicos

**Ubicación:** `/home/manolo/Documentos/000_LAB/nutricion/api_comercial`

---

## ⚡ INICIO RÁPIDO (Recomendado)

### Opción 1: Con Docker Compose (Más fácil)

```bash
cd /home/manolo/Documentos/000_LAB/nutricion/api_comercial

# Hacer script ejecutable
chmod +x quickstart.sh

# Ejecutar
./quickstart.sh
```

El API estará disponible en **http://localhost:8000**

### Opción 2: Docker Compose Manual

```bash
cd /home/manolo/Documentos/000_LAB/nutricion/api_comercial

# Copiar variables de entorno
cp .env.example .env

# Iniciar contenedores
docker compose up --build

# En otra terminal, verificar logs
docker compose logs -f api
```

---

## 📋 Verificar que Todo Funciona

### 1. Health Check
```bash
curl http://localhost:8000/health
# Respuesta esperada: {"status": "healthy", ...}
```

### 2. Documentación Swagger
Abre en el navegador: **http://localhost:8000/docs**

### 3. Crear un Ingrediente
```bash
curl -X POST http://localhost:8000/api/v1/ingredients \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Pollo",
    "calories_per_100g": 165,
    "proteins_per_100g": 31,
    "fats_per_100g": 3.6,
    "carbs_per_100g": 0
  }'
```

### 4. Crear un Producto Comercial
```bash
curl -X POST http://localhost:8000/api/v1/commercial-products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Pechuga de Pollo Campero",
    "brand": "Montesano",
    "supermarket": "Mercadona",
    "price_eur": 5.99,
    "calories_per_100g": 160,
    "proteins_per_100g": 30,
    "fats_per_100g": 4,
    "carbs_per_100g": 0
  }'
```

### 5. Crear un Plato
```bash
curl -X POST http://localhost:8000/api/v1/dishes \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Pollo al Horno",
    "servings_base": 2,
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
    "steps": []
  }'
```

### 6. Obtener Nutrientes del Plato
```bash
curl http://localhost:8000/api/v1/dishes/1/nutrition
# Respuesta: calorias, proteínas, grasas, carbohidratos totales y por porción
```

### 7. Búsqueda Semántica
```bash
curl -X POST http://localhost:8000/api/v1/ingredients/search-semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "pechuga",
    "limit": 5,
    "threshold": 0.5
  }'
```

---

## 🛑 Detener el Proyecto

```bash
# Parar contenedores pero guardar datos
docker compose stop

# Parar y eliminar contenedores
docker compose down

# Parar y eliminar todo (CUIDADO: borra la BD)
docker compose down -v
```

---

## 🔧 Desarrollo Local (Sin Docker)

Si quieres desarrollar localmente:

```bash
# 1. Crear virtual env
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar BD (requiere PostgreSQL con pgvector)
# Instalar: https://github.com/pgvector/pgvector

# 4. Ejecutar migraciones
alembic upgrade head

# 5. Iniciar API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📊 Estructura de Carpetas

```
api_comercial/
├── app/
│   ├── models/              # Modelos SQLAlchemy
│   │   ├── ingredient.py
│   │   ├── dish.py
│   │   ├── commercial_product.py
│   │   ├── dish_ingredient.py
│   │   └── dish_step.py
│   ├── schemas/             # Validación Pydantic
│   ├── routers/             # Endpoints FastAPI
│   │   ├── ingredients.py
│   │   ├── dishes.py
│   │   └── commercial_products.py
│   ├── services/            # Lógica de negocio
│   │   ├── embedding_service.py     (Búsqueda semántica)
│   │   └── nutrition_service.py     (Cálculo de nutrientes)
│   ├── config.py            # Configuración
│   ├── database.py          # Setup SQLAlchemy
│   └── main.py              # Aplicación FastAPI
├── alembic/
│   ├── versions/
│   │   └── 001_initial_schema.py
│   ├── env.py
│   └── script.py.mako
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── Dockerfile               # Imagen Docker
├── docker-compose.yml       # Orquestación
├── requirements.txt         # Dependencias
├── .env.example            # Variables de entorno
└── README.md               # Documentación
```

---

## 🔍 Endpoints Principales

### Ingredientes
- `POST   /api/v1/ingredients` — Crear
- `GET    /api/v1/ingredients` — Listar
- `GET    /api/v1/ingredients/{id}` — Obtener
- `PUT    /api/v1/ingredients/{id}` — Actualizar
- `DELETE /api/v1/ingredients/{id}` — Eliminar
- `POST   /api/v1/ingredients/search-semantic` — Búsqueda semántica

### Productos Comerciales
- `POST   /api/v1/commercial-products` — Crear
- `GET    /api/v1/commercial-products` — Listar
- `GET    /api/v1/commercial-products?supermarket=Mercadona` — Filtrar
- `POST   /api/v1/commercial-products/search-semantic` — Búsqueda semántica
- `GET    /api/v1/commercial-products/supermarkets/list` — Listar supermercados

### Platos
- `POST   /api/v1/dishes` — Crear con ingredientes
- `GET    /api/v1/dishes` — Listar
- `GET    /api/v1/dishes?dish_type=main&season=summer` — Filtrar
- `GET    /api/v1/dishes/{id}` — Obtener completo
- `GET    /api/v1/dishes/{id}/nutrition` — Nutrientes calculados
- `POST   /api/v1/dishes/{id}/recalculate-nutrition` — Recalcular

---

## 💾 Base de Datos

La BD está en un volumen Docker que persiste después de detener contenedores:

```bash
# Ver volúmenes
docker volume ls

# Ver datos (si necesitas acceder a PostgreSQL)
docker compose exec postgres psql -U nutricion_user -d nutricion_db

# Conectar desde cliente SQL externo:
# Host: localhost
# Puerto: 5432
# Usuario: nutricion_user
# Contraseña: nutricion_password_123
# BD: nutricion_db
```

---

## 🧪 Ejecutar Tests

```bash
# Todos los tests
docker compose exec api pytest tests/

# Con cobertura
docker compose exec api pytest --cov=app tests/

# Verbose
docker compose exec api pytest -v tests/
```

---

## 🐛 Troubleshooting

### "Port 5432 already in use"
```bash
# Cambiar puerto en docker-compose.yml o:
lsof -i :5432  # Encontrar proceso
kill -9 <PID>   # Matar proceso
```

### "pgvector extension not available"
- La imagen `pgvector/pgvector:pg15-latest` incluye la extensión
- Si usas PostgreSQL local, sigue: https://github.com/pgvector/pgvector

### "sentence-transformers download timeout"
- La primera ejecución descarga el modelo (~100MB)
- Ejecutar con timeout mayor:
  ```bash
  docker compose up --timeout 120
  ```

### API lenta en primera búsqueda semántica
- Normal: sentence-transformers carga el modelo en memoria
- Las búsquedas subsiguientes son rápidas

---

## 📝 Variables de Entorno (.env)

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

---

## 🎓 Siguientes Pasos

1. **Explorar API:** Abre http://localhost:8000/docs
2. **Crear datos de prueba:** Usa los endpoints curl anteriores
3. **Integración:** Conectar con la API anterior si lo deseas
4. **Importar datos:** Crear endpoints para bulk import de productos de supermercados
5. **Customizar:** Ajustar métodos de cocción, factores nutricionales, etc.

---

## 📞 Soporte

Si algo no funciona:

1. Revisa los logs: `docker compose logs -f api`
2. Verifica que Docker está corriendo: `docker --version`
3. Intenta reconstruir: `docker compose up --build --force-recreate`
4. Limpia todo: `docker compose down -v && docker system prune`

---

¡Listo! El proyecto está completamente configurado y listo para usar. 🚀
