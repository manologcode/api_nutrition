#!/usr/bin/env python3
"""
Script para procesar recetas desde una URL usando Gemini y crear platos en la API.

Uso:
    python scripts/recipe_from_url.py <URL> [--gemini-key <API_KEY>] [--api-url <API_URL>]

Ejemplo:
    python scripts/recipe_from_url.py "https://www.ejemplo.com/receta" --gemini-key "tu_api_key"
"""

import sys
import json
import argparse
import requests
from typing import Optional, Dict, Any
import os
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import google.generativeai as genai
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: Las librerías requeridas no están instaladas.")
    print("Instala con: pip install google-generativeai beautifulsoup4 requests")
    sys.exit(1)


class RecipeProcessor:
    """Procesa recetas desde URL usando Gemini."""
    
    def __init__(self, gemini_api_key: str, api_url: str = "http://localhost:8000"):
        """
        Inicializa el procesador.
        
        Args:
            gemini_api_key: Clave API de Google Generative AI
            api_url: URL base de la API de nutrición
        """
        self.api_url = api_url.rstrip('/')
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def fetch_url_content(self, url: str) -> str:
        """
        Descarga y extrae el contenido de una URL.
        
        Args:
            url: URL a procesar
            
        Returns:
            Contenido textual de la página
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Eliminar scripts, estilos y otros elementos no relevantes
            for script in soup(["script", "style", "meta", "link"]):
                script.decompose()
            
            # Obtener texto limpio
            text = soup.get_text(separator='\n', strip=True)
            return text[:5000]  # Limitar a 5000 caracteres para no exceder límites de API
            
        except requests.RequestException as e:
            print(f"Error descargando URL: {e}")
            sys.exit(1)
    
    def process_recipe_with_gemini(self, recipe_content: str) -> Dict[str, Any]:
        """
        Procesa el contenido de una receta con Gemini.
        
        Args:
            recipe_content: Contenido de la receta
            
        Returns:
            Diccionario con los datos del plato
        """
        prompt = """Analiza el siguiente contenido de receta y extrae la información en formato JSON.
        
El JSON debe contener exactamente esta estructura (completa todos los campos que puedas):
{
  "name": "Nombre del plato",
  "description": "Descripción breve del plato",
  "difficulty": "fácil|medio|difícil",
  "dish_type": "main|appetizer|dessert|breakfast|side|sauce",
  "season": "verano|invierno|todas",
  "servings_base": número de porciones,
  "prep_time_minutes": tiempo de preparación en minutos,
  "cook_time_minutes": tiempo de cocción en minutos,
  "instructions": "Instrucciones generales resumidas",
  "ingredients": [
    {
      "name_ini": "Nombre del ingrediente",
      "quantity": cantidad numérica,
      "unit": "g|ml|kg|unit|cup|tbsp|tsp|oz|lb"
    }
  ],
  "steps": [
    {
      "step_order": 1,
      "instruction": "Descripción del paso",
      "time_minutes": tiempo estimado o null,
      "cooking_type": "traditional|thermomix|null",
      "is_critical": true|false
    }
  ]
}

IMPORTANTE:
- Para cooking_type: usa "thermomix" si se menciona, sino "traditional"
- El quantity debe ser un número
- Los steps deben estar ordenados cronológicamente
- Si no hay información, omite el campo o usa null
- Devuelve SOLO el JSON, sin explicaciones

Contenido de la receta:
{recipe_content}"""

        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Intentar extraer JSON si está dentro de otros caracteres
            if '```json' in response_text:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                response_text = response_text[json_start:json_end]
            elif '```' in response_text:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                response_text = response_text[json_start:json_end]
            
            recipe_data = json.loads(response_text)
            return recipe_data
            
        except json.JSONDecodeError as e:
            print(f"Error procesando respuesta JSON de Gemini: {e}")
            print(f"Respuesta recibida: {response_text[:500]}")
            sys.exit(1)
        except Exception as e:
            print(f"Error llamando a Gemini: {e}")
            sys.exit(1)
    
    def validate_recipe_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida y limpia los datos de la receta.
        
        Args:
            data: Datos de la receta
            
        Returns:
            Datos validados y limpios
        """
        # Campos requeridos
        if 'name' not in data or not data['name']:
            print("Error: El plato debe tener un nombre")
            sys.exit(1)
        
        if 'ingredients' not in data or not data['ingredients']:
            print("Error: El plato debe tener al menos un ingrediente")
            sys.exit(1)
        
        # Validar ingredientes
        for ing in data.get('ingredients', []):
            if 'name_ini' not in ing or not ing['name_ini']:
                print(f"Error: Ingrediente sin nombre: {ing}")
                sys.exit(1)
            if 'quantity' not in ing or ing['quantity'] is None:
                ing['quantity'] = 100  # Cantidad por defecto
        
        # Validar pasos
        for step in data.get('steps', []):
            if 'instruction' not in step or not step['instruction']:
                print(f"Error: Paso sin instrucción: {step}")
                sys.exit(1)
            step['is_critical'] = step.get('is_critical', False)
            if step.get('cooking_type') not in ['traditional', 'thermomix', None]:
                step['cooking_type'] = 'traditional'
        
        # Valores por defecto
        data.setdefault('description', '')
        data.setdefault('difficulty', 'medio')
        data.setdefault('dish_type', 'main')
        data.setdefault('season', 'todas')
        data.setdefault('servings_base', 4)
        data.setdefault('prep_time_minutes', 15)
        data.setdefault('cook_time_minutes', 30)
        data.setdefault('instructions', '')
        data.setdefault('steps', [])
        
        return data
    
    def create_dish_in_api(self, recipe_data: Dict[str, Any]) -> bool:
        """
        Crea el plato en la API.
        
        Args:
            recipe_data: Datos del plato
            
        Returns:
            True si fue exitoso, False en caso contrario
        """
        endpoint = f"{self.api_url}/api/v1/dishes/complete"
        
        # Preparar payload - eliminar campos null
        payload = {
            "name": recipe_data['name'],
            "description": recipe_data.get('description', ''),
            "servings_base": recipe_data.get('servings_base', 4),
            "difficulty": recipe_data.get('difficulty', 'medio'),
            "prep_time_minutes": recipe_data.get('prep_time_minutes'),
            "cook_time_minutes": recipe_data.get('cook_time_minutes'),
            "dish_type": recipe_data.get('dish_type', 'main'),
            "season": recipe_data.get('season', 'todas'),
            "instructions": recipe_data.get('instructions', ''),
            "ingredients": recipe_data.get('ingredients', []),
            "steps": recipe_data.get('steps', [])
        }
        
        # Filtrar valores None
        payload = {k: v for k, v in payload.items() if v is not None}
        
        try:
            response = requests.post(
                endpoint,
                json=payload,
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                dish_id = response.json().get('id')
                print(f"✓ Plato creado exitosamente con ID: {dish_id}")
                print(f"  Nombre: {recipe_data['name']}")
                print(f"  Ingredientes: {len(recipe_data['ingredients'])}")
                print(f"  Pasos: {len(recipe_data['steps'])}")
                return True
            else:
                print(f"✗ Error creando plato (HTTP {response.status_code})")
                print(f"  Respuesta: {response.text[:200]}")
                return False
                
        except requests.RequestException as e:
            print(f"✗ Error conectando a la API: {e}")
            return False
    
    def process_url(self, url: str) -> bool:
        """
        Procesa una URL completa: descarga, procesa y crea el plato.
        
        Args:
            url: URL de la receta
            
        Returns:
            True si fue exitoso
        """
        print(f"📥 Descargando contenido de: {url}")
        recipe_content = self.fetch_url_content(url)
        print(f"✓ Contenido descargado ({len(recipe_content)} caracteres)")
        
        print("🤖 Procesando con Gemini...")
        recipe_data = self.process_recipe_with_gemini(recipe_content)
        print("✓ Receta procesada")
        
        print("🔍 Validando datos...")
        recipe_data = self.validate_recipe_data(recipe_data)
        print("✓ Datos validados")
        
        print("\n📊 Resumen del plato:")
        print(f"  Nombre: {recipe_data['name']}")
        print(f"  Tipo: {recipe_data['dish_type']}")
        print(f"  Dificultad: {recipe_data['difficulty']}")
        print(f"  Tiempo total: {recipe_data.get('prep_time_minutes', 0)} + {recipe_data.get('cook_time_minutes', 0)} min")
        print(f"  Porciones: {recipe_data['servings_base']}")
        print(f"  Ingredientes: {len(recipe_data['ingredients'])}")
        print(f"  Pasos: {len(recipe_data['steps'])}")
        
        print("\n📤 Creando plato en la API...")
        return self.create_dish_in_api(recipe_data)


def main():
    parser = argparse.ArgumentParser(
        description='Procesa una receta desde una URL usando Gemini y la carga en la API'
    )
    parser.add_argument('url', help='URL de la receta a procesar')
    parser.add_argument(
        '--gemini-key',
        default=os.getenv('GEMINI_API_KEY'),
        help='Clave API de Google Generative AI (o usa variable GEMINI_API_KEY)'
    )
    parser.add_argument(
        '--api-url',
        default='http://localhost:8000',
        help='URL base de la API (default: http://localhost:8000)'
    )
    
    args = parser.parse_args()
    
    if not args.gemini_key:
        print("Error: Se requiere la clave API de Gemini")
        print("Usa --gemini-key o establece la variable GEMINI_API_KEY")
        sys.exit(1)
    
    processor = RecipeProcessor(args.gemini_key, args.api_url)
    success = processor.process_url(args.url)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
