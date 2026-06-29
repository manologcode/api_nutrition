# Estructura para crear un plato completo con ingredientes

## Endpoint
```
POST /api/v1/dishes/complete
```

## Estructura JSON de entrada

```json
{
  "name": "Pollo al Horno con Verduras",
  "description": "Pechuga de pollo jugosa cocinada en horno acompañada de verduras de temporada",
  "servings_base": 4,
  "difficulty": "fácil",
  "prep_time_minutes": 15,
  "cook_time_minutes": 35,
  "dish_type": "main",
  "season": "verano",
  "image_url": "https://ejemplo.com/imagenes/pollo-horno.jpg",
  "instructions": "1. Precalentar horno a 180°C\n2. Sazonar la pechuga\n3. Colocar verduras alrededor\n4. Hornear 30-35 minutos\n5. Dejar reposar 5 minutos antes de servir",
  "ingredients": [
    {
      "name_ini": "Pechuga de pollo",
      "quantity": 800,
      "unit": "g"
    },
    {
      "name_ini": "Zanahorias",
      "quantity": 300,
      "unit": "g"
    },
    {
      "name_ini": "Brócoli",
      "quantity": 400,
      "unit": "g"
    },
    {
      "name_ini": "Aceite de oliva",
      "quantity": 3,
      "unit": "tbsp"
    },
    {
      "name_ini": "Sal",
      "quantity": 1,
      "unit": "tsp"
    },
    {
      "name_ini": "Pimienta",
      "quantity": 0.5,
      "unit": "tsp"
    }
  ],
  "steps": [
    {
      "step_order": 1,
      "instruction": "Precalentar el horno a 180°C",
      "time_minutes": 10,
      "cooking_type": "traditional",
      "is_critical": true
    },
    {
      "step_order": 2,
      "instruction": "Limpiar y sazonar la pechuga de pollo con sal y pimienta",
      "time_minutes": 5,
      "cooking_type": "traditional",
      "is_critical": false
    },
    {
      "step_order": 3,
      "instruction": "Pelar y cortar las zanahorias en juliana",
      "time_minutes": 8,
      "cooking_type": "traditional",
      "is_critical": false
    },
    {
      "step_order": 4,
      "instruction": "Cortar el brócoli en floretes",
      "time_minutes": 5,
      "cooking_type": "traditional",
      "is_critical": false
    },
    {
      "step_order": 5,
      "instruction": "Colocar la pechuga en una bandeja de horno y rodearla con las verduras",
      "time_minutes": 5,
      "cooking_type": "traditional",
      "is_critical": false
    },
    {
      "step_order": 6,
      "instruction": "Rociar con aceite de oliva",
      "time_minutes": 2,
      "cooking_type": "traditional",
      "is_critical": false
    },
    {
      "step_order": 7,
      "instruction": "Hornear durante 30-35 minutos hasta que la pechuga esté cocida",
      "time_minutes": 35,
      "cooking_type": "traditional",
      "is_critical": true
    },
    {
      "step_order": 8,
      "instruction": "Dejar reposar 5 minutos antes de servir",
      "time_minutes": 5,
      "cooking_type": "traditional",
      "is_critical": false
    }
  ]
}
```

## Descripción de campos

### Campos del Plato (Dish)
- **name** (string, REQUERIDO): Nombre del plato
- **description** (string, opcional): Descripción detallada
- **servings_base** (integer, opcional): Número de porciones (default: 1)
- **difficulty** (string, opcional): Nivel de dificultad (ej: "fácil", "medio", "difícil")
- **prep_time_minutes** (integer, opcional): Tiempo de preparación en minutos
- **cook_time_minutes** (integer, opcional): Tiempo de cocción en minutos
- **dish_type** (string, opcional): Tipo de plato (ej: "main", "appetizer", "dessert", "breakfast")
- **season** (enum, opcional): Temporada ("verano", "invierno", "todas") - default: "todas"
- **image_url** (string, opcional): URL de la imagen del plato
- **instructions** (string, opcional): Instrucciones de preparación detalladas
- **ingredients** (array, REQUERIDO): Lista de ingredientes
- **steps** (array, opcional): Lista de pasos de preparación

### Campos de cada Ingrediente
- **name_ini** (string, REQUERIDO): Nombre inicial del ingrediente
- **quantity** (number, REQUERIDO): Cantidad del ingrediente
- **unit** (string, opcional): Unidad de medida (g, ml, kg, oz, lb, cup, tbsp, tsp, unit, etc.)

### Campos de cada Paso
- **step_order** (integer, REQUERIDO): Orden del paso (1, 2, 3, etc.)
- **instruction** (string, REQUERIDO): Descripción del paso
- **time_minutes** (integer, opcional): Tiempo en minutos para este paso
- **cooking_type** (string, opcional): Tipo de cocción ("traditional", "thermomix")
- **is_critical** (boolean, opcional): Marca si es un paso crítico (default: false)

## Ejemplo cURL

```bash
curl -X POST http://localhost:8000/api/v1/dishes/complete \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Pollo al Horno con Verduras",
    "description": "Pechuga de pollo jugosa cocinada en horno",
    "servings_base": 4,
    "difficulty": "fácil",
    "prep_time_minutes": 15,
    "cook_time_minutes": 35,
    "dish_type": "main",
    "season": "verano",
    "image_url": "https://ejemplo.com/pollo-horno.jpg",
    "instructions": "Precalentar horno a 180°C, sazonar pollo, hornear 30-35 minutos",
    "ingredients": [
      {
        "name_ini": "Pechuga de pollo",
        "quantity": 800,
        "unit": "g"
      },
      {
        "name_ini": "Zanahorias",
        "quantity": 300,
        "unit": "g"
      },
      {
        "name_ini": "Brócoli",
        "quantity": 400,
        "unit": "g"
      }
    ],
    "steps": [
      {
        "step_order": 1,
        "instruction": "Precalentar el horno a 180°C",
        "time_minutes": 10,
        "cooking_type": "traditional",
        "is_critical": true
      },
      {
        "step_order": 2,
        "instruction": "Limpiar y sazonar la pechuga",
        "time_minutes": 5,
        "cooking_type": "traditional"
      },
      {
        "step_order": 3,
        "instruction": "Hornear durante 30-35 minutos",
        "time_minutes": 35,
        "cooking_type": "traditional",
        "is_critical": true
      }
    ]
  }'
```

## Respuesta esperada (DishResponse)

```json
{
  "id": 1,
  "name": "Pollo al Horno con Verduras",
  "description": "Pechuga de pollo jugosa cocinada en horno acompañada de verduras de temporada",
  "servings_base": 4,
  "difficulty": "fácil",
  "prep_time_minutes": 15,
  "cook_time_minutes": 35,
  "dish_type": "main",
  "season": "verano",
  "image_url": "https://ejemplo.com/imagenes/pollo-horno.jpg",
  "calories_total": 1280.0,
  "proteins_total": 128.0,
  "fats_total": 64.0,
  "carbs_total": 96.0,
  "instructions": "1. Precalentar horno a 180°C...",
  "created_at": "2026-06-27T10:30:00",
  "updated_at": "2026-06-27T10:30:00",
  "ingredients": [
    {
      "id": 1,
      "ingredient_id": null,
      "commercial_product_id": null,
      "quantity": 800,
      "unit": "g",
      "cooking_method": null,
      "name_ini": "Pechuga de pollo"
    },
    {
      "id": 2,
      "ingredient_id": null,
      "commercial_product_id": null,
      "quantity": 300,
      "unit": "g",
      "cooking_method": null,
      "name_ini": "Zanahorias"
    },
    {
      "id": 3,
      "ingredient_id": null,
      "commercial_product_id": null,
      "quantity": 400,
      "unit": "g",
      "cooking_method": null,
      "name_ini": "Brócoli"
    }
  ],
  "steps": []
}
```

## Unidades de medida soportadas

- **g**: Gramos
- **ml**: Mililitros
- **kg**: Kilogramos
- **oz**: Onzas
- **lb**: Libras
- **cup**: Taza
- **tbsp**: Cucharada
- **tsp**: Cucharadita
- **unit**: Unidad genérica (para contar items individuales)

## Notas importantes

1. El campo `name_ini` es OBLIGATORIO para cada ingrediente
2. El campo `quantity` es OBLIGATORIO para cada ingrediente
3. El campo `step_order` es OBLIGATORIO para cada paso
4. El campo `instruction` es OBLIGATORIO para cada paso
5. El endpoint calcula automáticamente los valores nutricionales totales del plato
6. Los ingredientes se crean sin ID de `ingredient` o `commercial_product` inicialmente (null)
7. Los pasos se crean con el orden especificado
8. Posteriormente puedes actualizar los ingredientes para vincularlos con ingredientes o productos comerciales existentes
9. El `season` por defecto es "todas" si no se especifica
10. El `is_critical` por defecto es false si no se especifica
