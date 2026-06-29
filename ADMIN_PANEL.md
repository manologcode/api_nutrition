# 🔐 Panel de Administración

Sistema de administración con autenticación básica para gestionar y monitorear los datos de la API de Nutrición.

## 📋 Características

- ✅ Autenticación básica con usuario y contraseña
- ✅ Credenciales almacenadas en variables de entorno
- ✅ Sesiones seguras con tokens
- ✅ Dashboard con resumen completo de datos
- ✅ Interfaz moderna con Jinja2
- ✅ Protección de rutas admin

## 🚀 Acceso Rápido

### 1. Configurar Credenciales

Edita tu archivo `.env`:

```bash
# Admin Authentication
ADMIN_USERNAME=admin
ADMIN_PASSWORD=tu_contraseña_segura
SECRET_KEY=una-clave-secreta-larga-y-aleatoria
```

### 2. Acceder al Panel

Una vez que el servidor está corriendo:

```
http://localhost:8000/panel
```

**Credenciales por defecto:**
- Usuario: `admin`
- Contraseña: `admin123`

### 3. Login y Dashboard

1. Ingresa tus credenciales
2. Se creará una sesión segura (cookie httponly)
3. Verás el dashboard con estadísticas completas

## 📊 Dashboard

El panel muestra:

### 🎯 Tarjetas de Estadísticas (Resumen Rápido)
- **📦 Ingredientes:** Total de ingredientes registrados
- **🛒 Productos Comerciales:** Total de productos importados
- **🍽️ Platos:** Total de platos registrados

### 📈 Estadísticas Detalladas

#### Ingredientes
- Total de ingredientes
- Desglose por categoría
- Estado de cada categoría

#### Productos Comerciales
- Total de productos por supermercado
- Cantidad con embeddings generados
- Cantidad sin embeddings
- Porcentaje de completitud de embeddings

#### Platos
- Nombre del plato
- Cantidad de ingredientes
- Cantidad de pasos
- Estado de completitud

#### Estado de Base de Datos
- Total de registros por tabla
- Total de embeddings generados
- Supermercados disponibles
- Última actualización

## 🔐 Autenticación

### Flujo de Login

```
GET /panel/login          → Formulario de login
    ↓
POST /panel/login         → Procesa credenciales
    ↓
Verifica usuario/contraseña contra variables de entorno
    ↓
Si son correctas:
  - Crea sesión con token seguro
  - Establece cookie httponly
  - Redirige a dashboard
    
Si son incorrectas:
  - Muestra error
  - Permanece en login
```

### Seguridad de Sesión

- **Tokens:** Generados con `secrets.token_urlsafe(32)`
- **Cookies:** Marcadas como `httponly` para prevenir XSS
- **Duración:** 24 horas por defecto
- **Validación:** Todas las rutas protegidas verifican la sesión

## 🛠️ Rutas del Admin

### Públicas (sin autenticación)
- `GET /panel/login` - Formulario de login
- `POST /panel/login` - Procesar login

### Protegidas (requieren sesión)
- `GET /panel/dashboard` - Panel principal
- `GET /panel/logout` - Cerrar sesión

## 🔧 Configuración

### En tu `.env`:

```
# Credenciales
ADMIN_USERNAME=tu_usuario
ADMIN_PASSWORD=tu_contraseña_segura

# Clave secreta (para futuras mejoras)
SECRET_KEY=clave-muy-segura-y-larga
```

### Valores Recomendados

```bash
# Generador de contraseña segura en Python
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## 📦 Dependencias Nuevas

Las siguientes dependencias se añadieron a `requirements.txt`:

```
jinja2==3.1.2           # Templating
python-multipart==0.0.6  # Formularios POST
passlib[bcrypt]==1.7.4  # Hash de contraseñas (preparado para futuro)
```

## 📁 Estructura de Archivos

```
app/
├── templates/              # Plantillas Jinja2
│   ├── base.html          # Layout base
│   ├── login.html         # Página de login
│   └── dashboard.html     # Dashboard con estadísticas
├── routers/
│   └── admin.py           # Router de admin
├── utils/
│   └── admin_auth.py      # Utilidades de autenticación
└── config.py              # Configuración actualizada
```

## 🎨 Interfaz

### Tema
- Gradiente moderno (violeta a purpura)
- Diseño responsive
- Cards con hover effects
- Tablas informativas

### Colores
- **Principal:** `#667eea` (violeta)
- **Secundario:** `#764ba2` (púrpura)
- **Éxito:** Verde
- **Advertencia:** Naranja
- **Error:** Rojo

## 🧪 Testing Manual

### Test 1: Login Correcto
```bash
curl -X POST http://localhost:8000/panel/login \
  -d "username=admin&password=admin123" \
  -v
```

Expected: `303 See Other` → redirige a `/panel/dashboard`

### Test 2: Login Incorrecto
```bash
curl -X POST http://localhost:8000/panel/login \
  -d "username=admin&password=wrong" \
  -v
```

Expected: `303 See Other` → redirige a `/panel/login?error=...`

### Test 3: Sin Sesión
```bash
curl http://localhost:8000/panel/dashboard -v
```

Expected: `303 See Other` → redirige a `/panel/login`

### Test 4: Con Sesión
```bash
# 1. Login
TOKEN=$(curl -s -c cookies.txt -X POST http://localhost:8000/panel/login \
  -d "username=admin&password=admin123" \
  -L | grep -o '"token":"[^"]*' | cut -d'"' -f4)

# 2. Acceder con cookie
curl -b cookies.txt http://localhost:8000/panel/dashboard
```

Expected: `200 OK` con HTML del dashboard

## 🔄 Sesiones

### Crear Sesión (Login)
```python
from app.utils.admin_auth import session_manager

token = session_manager.create_session("admin")
# Set cookie: admin_session=token
```

### Validar Sesión
```python
from app.utils.admin_auth import get_admin_session

session = get_admin_session(request)  # Valida automáticamente
```

### Eliminar Sesión (Logout)
```python
token = request.cookies.get("admin_session")
session_manager.delete_session(token)
# Delete cookie: admin_session
```

## 📊 Consultas SQL del Dashboard

### Ingredientes por Categoría
```sql
SELECT category, COUNT(*) FROM ingredients GROUP BY category;
```

### Productos por Supermercado
```sql
SELECT 
  supermarket,
  COUNT(*) as total,
  COUNT(CASE WHEN name_embedding IS NOT NULL THEN 1 END) as con_embeddings,
  COUNT(CASE WHEN name_embedding IS NULL THEN 1 END) as sin_embeddings
FROM commercial_products
GROUP BY supermarket;
```

### Platos con Ingredientes y Pasos
```sql
SELECT 
  d.name,
  COUNT(DISTINCT di.id) as ingredients_count,
  COUNT(DISTINCT ds.id) as steps_count
FROM dishes d
LEFT JOIN dish_ingredients di ON d.id = di.dish_id
LEFT JOIN dish_steps ds ON d.id = ds.dish_id
GROUP BY d.id;
```

## 🚨 Troubleshooting

### Error: "No module named 'jinja2'"
```bash
pip install -r requirements.txt
```

### Error: "Template not found"
Asegúrate que la carpeta `app/templates/` existe con los archivos HTML.

### Error: "Invalid session"
- Intenta hacer logout y login nuevamente
- Verifica las cookies del navegador
- Limpia el navegador (Ctrl+Shift+Delete)

### Dashboard vacío
Verifica que hay datos en la base de datos:
```bash
docker compose exec postgres psql -U nutricion_user -d nutricion_db -c "SELECT COUNT(*) FROM ingredients;"
```

## 🔒 Seguridad en Producción

### ⚠️ IMPORTANTE: Cambios Recomendados

1. **Cambiar credenciales por defecto**
   ```bash
   ADMIN_USERNAME=nombre_unico
   ADMIN_PASSWORD=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
   ```

2. **Usar HTTPS**
   ```python
   # En router/admin.py, cambiar:
   secure=True  # en set_cookie()
   samesite="Strict"
   ```

3. **Implementar Rate Limiting**
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   ```

4. **Agregar Logs de Auditoría**
   ```python
   logger.info(f"Admin login: {username} at {datetime.utcnow()}")
   ```

5. **Implementar 2FA (Futuro)**
   - Integrar TOTP (Time-based One-Time Password)
   - Enviar códigos por email

## 📝 Próximos Pasos

### Mejoras Planeadas
- [ ] Cambio de contraseña desde el panel
- [ ] Log de accesos
- [ ] 2FA (autenticación de dos factores)
- [ ] Exportar datos (CSV, JSON)
- [ ] Gráficos interactivos
- [ ] Gestión de usuarios (múltiples admins)
- [ ] Historial de cambios

## 📚 Documentación Adicional

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Jinja2 Template Engine](https://jinja.palletsprojects.com/)
- [Passlib Documentation](https://passlib.readthedocs.io/)

---

**Creado:** 2024
**Versión:** 1.0
**Estado:** Producción-Ready (con cambios recomendados)
