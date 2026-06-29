# Servicio de Embeddings Local - Jina Embeddings v2 Base ES

## Descripción

El servicio `LocalEmbeddingService` proporciona la capacidad de generar embeddings de texto de forma local, sin necesidad de APIs externas. Utiliza el modelo **jina-embeddings-v2-base-es** optimizado para español.

## Características

- ✅ **Sin dependencias externas**: Toda la generación de embeddings ocurre localmente
- ✅ **Optimizado para español**: Modelo jina-embeddings-v2-base-es
- ✅ **Procesamiento en lotes**: Generar múltiples embeddings de forma eficiente
- ✅ **Búsqueda semántica**: Encontrar textos similares en un corpus
- ✅ **Cálculo de similitud**: Comparar la similitud entre dos textos
- ✅ **Singleton**: Una sola instancia del modelo en memoria

## Instalación

Las dependencias necesarias se encuentran en `requirements.txt`:

```bash
pip install -r requirements.txt
```

Dependencias principales:
- `sentence-transformers==2.2.2` - Framework para embeddings
- `torch>=2.0.0` - Backend de computación

## Uso Básico

### 1. Generar un embedding individual

```python
from app.services.local_embedding_service import LocalEmbeddingService

service = LocalEmbeddingService.get_instance()
text = "Ensalada de tomate y lechuga"
embedding = service.generate_embedding(text)
print(embedding)  # Lista de 768 valores float
```

### 2. Generar embeddings en lote (más eficiente)

```python
texts = [
    "Ensalada de tomate y lechuga",
    "Pollo a la plancha",
    "Arroz blanco con verduras"
]
embeddings = service.generate_embeddings_batch(texts)
# Retorna lista de listas de floats
```

### 3. Calcular similitud entre dos textos

```python
similarity = service.similarity(
    "Tomate rojo fresco",
    "Tomate rojo"
)
print(f"Similitud: {similarity}")  # Valor entre -1 y 1
```

### 4. Búsqueda semántica en un corpus

```python
corpus = [
    "Manzana roja dulce",
    "Plátano amarillo maduro",
    "Naranja jugosa",
    "Carne de pollo tierna",
    "Pescado blanco fresco"
]

results = service.semantic_search("Frutas", corpus, top_k=3)
# Retorna:
# [
#     {'text': 'Manzana roja dulce', 'score': 0.8234},
#     {'text': 'Naranja jugosa', 'score': 0.7891},
#     {'text': 'Plátano amarillo maduro', 'score': 0.7654}
# ]
```

## Métodos Disponibles

### `get_instance(model_name: str = "jinaai/jina-embeddings-v2-base-es") -> LocalEmbeddingService`
Obtiene o crea la instancia singleton del servicio.

### `generate_embedding(text: str) -> List[float]`
Genera un embedding para un texto individual.
- **Parámetro**: `text` - Texto a embedear
- **Retorna**: Lista de 768 floats o None si hay error

### `generate_embeddings_batch(texts: List[str]) -> List[List[float]]`
Genera embeddings para múltiples textos (más eficiente).
- **Parámetro**: `texts` - Lista de textos
- **Retorna**: Lista de listas de floats o None si hay error

### `generate_embedding_numpy(text: str) -> np.ndarray`
Genera un embedding como array numpy (útil para cálculos).
- **Parámetro**: `text` - Texto a embedear
- **Retorna**: Array numpy o None si hay error

### `similarity(text1: str, text2: str) -> float`
Calcula similitud coseno entre dos textos.
- **Retorna**: Valor entre -1 y 1 (1 = idénticos, -1 = opuestos)

### `semantic_search(query: str, corpus: List[str], top_k: int = 5) -> List[dict]`
Busca los textos más similares a una query en un corpus.
- **Parámetros**:
  - `query` - Texto de búsqueda
  - `corpus` - Lista de textos donde buscar
  - `top_k` - Número de resultados (default: 5)
- **Retorna**: Lista de dicts con 'text' y 'score'

### `embedding_dim: int`
Propiedad que retorna la dimensión de los embeddings (768 para este modelo).

### `clear_cache()`
Libera la memoria del modelo.

## Características Técnicas

- **Modelo**: jinaai/jina-embeddings-v2-base-es
- **Dimensión de embedding**: 768
- **Tipo de similitud**: Coseno
- **Idoma**: Español (optimizado)
- **Caché**: Modelos descargados en `.cache/models/`

## Diferencias con EmbeddingService (Ollama)

| Característica | LocalEmbeddingService | EmbeddingService (Ollama) |
|---|---|---|
| Dependencia externa | ❌ No | ✅ Sí (servidor Ollama) |
| Velocidad inicial | Lenta (primera carga) | Rápida |
| Velocidad procesamiento | Rápida | Media |
| Memoria utilizada | Alta (~500MB) | Baja |
| Idioma | Español | Configurable |
| Escalabilidad | Limitada (un proceso) | Alta |

## Ejemplo Completo de Integración

```python
# En un router/controlador
from app.services.local_embedding_service import LocalEmbeddingService
from sqlalchemy.orm import Session

async def create_ingredient_with_embedding(
    ingredient_name: str,
    db: Session
):
    embedding_service = LocalEmbeddingService.get_instance()
    
    # Generar embedding
    embedding_vector = embedding_service.generate_embedding(ingredient_name)
    
    # Guardar en BD
    ingredient = Ingredient(
        name=ingredient_name,
        name_embedding=embedding_vector,
        # ... otros campos
    )
    db.add(ingredient)
    db.commit()
    
    return ingredient
```

## Notas de Rendimiento

1. **Primera carga**: El modelo se descarga e inicializa la primera vez (~500MB, puede tomar unos minutos)
2. **Procesamiento en lotes**: Usar `generate_embeddings_batch()` es más eficiente que múltiples llamadas individuales
3. **Memoria**: El modelo reside en memoria GPU/CPU. Considerar para deployments con recursos limitados
4. **Concurrencia**: El servicio es thread-safe pero no GPU-safe en múltiples procesos

## Troubleshooting

### Error: "No module named 'sentence_transformers'"
```bash
pip install sentence-transformers==2.2.2
```

### Error: "CUDA out of memory"
- Usar CPU: Configurar `CUDA_VISIBLE_DEVICES=""` antes de iniciar
- Reducir batch size

### Modelo no se descarga
```bash
# Forzar descarga manual
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('jinaai/jina-embeddings-v2-base-es')"
```

## Cambiar Modelo

Para usar otro modelo Jina o diferente:

```python
from app.services.local_embedding_service import LocalEmbeddingService

# Usar otro modelo
service = LocalEmbeddingService.get_instance(
    model_name="jinaai/jina-embeddings-v2-base-en"  # Inglés
)
```

## Recursos

- [Jina AI Embeddings](https://jina.ai/embeddings/)
- [Sentence Transformers](https://www.sbert.net/)
- [HuggingFace Model Card](https://huggingface.co/jinaai/jina-embeddings-v2-base-es)
