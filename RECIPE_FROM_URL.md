# Script: Recipe from URL

Script para procesar recetas desde una URL usando Google Gemini y crear platos automáticamente en la API.

## Características

✓ Descarga contenido de una receta desde cualquier URL  
✓ Procesa el contenido con Google Gemini  
✓ Extrae automáticamente:
  - Nombre, descripción y tipo de plato
  - Ingredientes con cantidades
  - Pasos de preparación (thermomix o tradicional)
  - Tiempos de preparación y cocción
  - Dificultad y temporada

✓ Crea el plato automáticamente en la API

## Requisitos

### Dependencias Python
```bash
pip install google-generativeai beautifulsoup4 requests
```

### Clave API de Google Gemini
1. Ve a: https://aistudio.google.com/app/apikeys
2. Crea una nueva clave API
3. Guárdala de forma segura

## Uso

### Opción 1: Pasar la clave como argumento
```bash
python scripts/recipe_from_url.py "https://www.ejemplo.com/receta" --gemini-key "tu_api_key"
```

### Opción 2: Usar variable de entorno
```bash
export GEMINI_API_KEY="tu_api_key"
python scripts/recipe_from_url.py "https://www.ejemplo.com/receta"
```

### Opción 3: Especificar URL de API personalizada
```bash
python scripts/recipe_from_url.py "https://www.ejemplo.com/receta" \
  --gemini-key "tu_api_key" \
  --api-url "http://api.ejemplo.com:8000"
```

## Ejemplos

### Ejemplo 1: Receta simple
```bash
python scripts/recipe_from_url.py "https://www.recetasdecocina.es/pollo-al-horno"
```

### Ejemplo 2: Con variable de entorno
```bash
export GEMINI_API_KEY="AIzaSyD..."
python scripts/recipe_from_url.py "https://www.allrecipes.com/recipe/1234/"
```

### Ejemplo 3: API en servidor remoto
```bash
python scripts/recipe_from_url.py "https://www.receta.com/pasta" \
  --gemini-key "AIzaSyD..." \
  --api-url "http://api.nutricion.com:8000"
```

## Flujo de procesamiento

```
1. URL → Descargar contenido
2. Contenido → Gemini (extrae estructura)
3. JSON → Validación y limpieza
4. Datos → POST /api/v1/dishes/complete
5. Plato → Guardado en BD con nutrientes calculados
```

## Campos extraídos automáticamente

### Plato (Dish)
- **name** ⭐ Nombre del plato (requerido)
- **description** Descripción breve
- **difficulty** Dificultad (fácil|medio|difícil)
- **dish_type** Tipo (main|appetizer|dessert|breakfast|side|sauce)
- **season** Temporada (verano|invierno|todas)
- **servings_base** Número de porciones
- **prep_time_minutes** Tiempo de preparación
- **cook_time_minutes** Tiempo de cocción
- **instructions** Instrucciones generales

### Ingredientes
- **name_ini** ⭐ Nombre del ingrediente
- **quantity** ⭐ Cantidad
- **unit** Unidad (g, ml, kg, cup, tbsp, tsp, oz, lb, unit)

### Pasos
- **step_order** Orden del paso
- **instruction** Descripción del paso
- **time_minutes** Tiempo estimado
- **cooking_type** Tipo (traditional|thermomix)
- **is_critical** Si es crítico

## Ejemplo de salida

```
📥 Descargando contenido de: https://www.ejemplo.com/receta
✓ Contenido descargado (4856 caracteres)
🤖 Procesando con Gemini...
✓ Receta procesada
🔍 Validando datos...
✓ Datos validados

📊 Resumen del plato:
  Nombre: Pollo al Horno con Verduras
  Tipo: main
  Dificultad: fácil
  Tiempo total: 15 + 35 min
  Porciones: 4
  Ingredientes: 7
  Pasos: 8

📤 Creando plato en la API...
✓ Plato creado exitosamente con ID: 42
  Nombre: Pollo al Horno con Verduras
  Ingredientes: 7
  Pasos: 8
```

## Comportamiento de Gemini

El modelo:

✓ **Identifica automáticamente**:
  - Si es receta para thermomix o cocina tradicional
  - Dificultad del plato
  - Tipo de plato (principal, postre, etc.)
  - Temporada apropiada

✓ **Completa datos faltantes**:
  - Tiempos estimados si no los encuentra
  - Dificultad predeterminada: "medio"
  - Tipo predeterminado: "main"
  - Porciones predeterminadas: 4

✓ **Ordena automáticamente**:
  - Pasos en orden cronológico
  - Ingredientes lógicamente

## Limitaciones

- Máximo 5000 caracteres de contenido web (por límites de API)
- Requiere conexión a Internet
- Requiere conexión a Google Gemini API
- Requiere API local ejecutándose

## Solución de problemas

### Error: "Las librerías requeridas no están instaladas"
```bash
pip install google-generativeai beautifulsoup4 requests
```

### Error: "Se requiere la clave API de Gemini"
```bash
export GEMINI_API_KEY="tu_clave_aqui"
```

### Error: "Error conectando a la API"
- Verifica que la API esté ejecutándose en el puerto correcto
- Comprueba la URL con `--api-url`

### Error: "Error procesando respuesta JSON"
- La receta puede no tener estructura clara
- Intenta con una receta más estructurada

## Variación de comportamiento según Gemini

El modelo puede variar en:
- Identificación de ingredientes específicos
- Tiempos estimados
- Orden de pasos
- Clasificación de dificultad

Para mejores resultados, usa recetas de sitios reconocidos con estructura clara.

## Flujo de datos

```
URL web
  ↓
[BeautifulSoup] → Contenido limpio
  ↓
[Gemini] → JSON estructurado
  ↓
[Validación] → Limpieza y valores por defecto
  ↓
[API POST] → Créación en BD
  ↓
[NutritionService] → Cálculo de nutrientes (si hay ingredientes vinculados)
```

## API Endpoint usado

```
POST /api/v1/dishes/complete

Estructura esperada:
{
  "name": "string (required)",
  "description": "string",
  "servings_base": "integer",
  "difficulty": "string",
  "prep_time_minutes": "integer",
  "cook_time_minutes": "integer",
  "dish_type": "string",
  "season": "enum (verano|invierno|todas)",
  "instructions": "string",
  "ingredients": [
    {
      "name_ini": "string (required)",
      "quantity": "float (required)",
      "unit": "string"
    }
  ],
  "steps": [
    {
      "step_order": "integer",
      "instruction": "string",
      "time_minutes": "integer",
      "cooking_type": "string",
      "is_critical": "boolean"
    }
  ]
}
```

## Mejoras futuras

- [ ] Soporte para múltiples LLMs (Claude, GPT, etc.)
- [ ] Extracción de imágenes
- [ ] Vinculación automática con ingredientes existentes
- [ ] Cálculo automático de nutrientes
- [ ] Caché de recetas procesadas
- [ ] Validación de ingredientes contra BD
- [ ] Generación de shopping list

## Licencia

Mismo que el proyecto principal
