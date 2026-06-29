"""
Ejemplo de uso del servicio de embeddings local con Jina
"""

from app.services.local_embedding_service import LocalEmbeddingService

# Opción 1: Obtener la instancia singleton
embedding_service = LocalEmbeddingService.get_instance()

# Generar embedding para un texto individual
text = "Ensalada de tomate y lechuga"
embedding = embedding_service.generate_embedding(text)
print(f"Embedding generado: {embedding[:5]}...")  # Mostrar primeros 5 valores

# Generar embeddings para múltiples textos (más eficiente)
texts = [
    "Ensalada de tomate y lechuga",
    "Pollo a la plancha",
    "Arroz blanco con verduras"
]
embeddings = embedding_service.generate_embeddings_batch(texts)
print(f"Se generaron {len(embeddings)} embeddings")

# Calcular similitud entre dos textos
similarity = embedding_service.similarity(
    "Tomate rojo fresco",
    "Tomate rojo"
)
print(f"Similitud: {similarity}")

# Búsqueda semántica
corpus = [
    "Manzana roja dulce",
    "Plátano amarillo maduro",
    "Naranja jugosa",
    "Carne de pollo tierna",
    "Pescado blanco fresco"
]

query = "Frutas rojas"
results = embedding_service.semantic_search(query, corpus, top_k=3)
print(f"Resultados de búsqueda para '{query}':")
for result in results:
    print(f"  - {result['text']}: {result['score']:.4f}")

# Dimensión del embedding
print(f"Dimensión del embedding: {embedding_service.embedding_dim}")
