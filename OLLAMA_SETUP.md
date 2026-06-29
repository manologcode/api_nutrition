# Configuración de Ollama para Embeddings

Este proyecto usa **Ollama** para generar embeddings de texto de forma local. Ollama ejecuta modelos LLM en máquinas locales.

## Requisitos

- Ollama instalado en un servidor local o remoto
- El servidor debe ser accesible desde los contenedores Docker
- Modelo de embeddings descargado (ej: `nomic-embed-text`)

## Instalación de Ollama

### En Linux/Mac

```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Con Docker

```bash
docker run -d \
  --name ollama \
  -p 11434:11434 \
  -v ollama:/root/.ollama \
  ollama/ollama
```

## Descargar modelo de embeddings

```bash
# Descargar modelo nomic-embed-text (recomendado, ~250MB)
ollama pull nomic-embed-text

# O usar otro modelo disponible
ollama pull mistral
ollama pull neural-chat
```

Ver modelos disponibles: https://ollama.ai/library

## Configuración en Docker Compose

Las variables de entorno en `.env` o `docker-compose.yml`:

```env
OLLAMA_HOST=http://192.168.1.69:11434
OLLAMA_MODEL=nomic-embed-text
BATCH_SIZE=32
```

### Notas importantes:

- **IP correcta**: Reemplazar `192.168.1.69` con la IP real de tu servidor Ollama
- **Puerto**: Por defecto Ollama usa puerto `11434`
- **Modelo**: El modelo debe estar descargado en el servidor Ollama
- **Red**: Los contenedores deben poder alcanzar el servidor (misma red local)

## Probar conexión a Ollama

```bash
# Probar que Ollama responde
curl http://192.168.1.69:11434/api/tags

# Probar generar embeddings
curl -X POST http://192.168.1.69:11434/api/embed \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nomic-embed-text",
    "input": ["Hola mundo", "Test de embeddings"]
  }'
```

## Uso del script de embeddings

Con Ollama configurado:

```bash
# Usar configuración por defecto
cd api_comercial
python scripts/generate_embeddings.py

# Especificar host y modelo
python scripts/generate_embeddings.py \
  --ollama-host http://192.168.1.69:11434 \
  --ollama-model nomic-embed-text \
  --batch-size 32
```

## Solución de problemas

### Error: "Connection refused" o "Timeout"

1. Verificar que Ollama está corriendo: `ps aux | grep ollama`
2. Verificar IP correcta: `hostname -I`
3. Verificar puerto: `netstat -tlnp | grep 11434`
4. Probar conexión: `curl http://192.168.1.69:11434/api/tags`

### Error: "Model not found"

```bash
# Descargar el modelo en el servidor Ollama
ollama pull nomic-embed-text

# Verificar modelos disponibles
ollama list
```

### Lentitud en generar embeddings

- Aumentar `BATCH_SIZE` (más items por batch)
- Usar modelo más ligero
- Asegurar que Ollama tiene suficientes recursos

## Modelos recomendados para embeddings

| Modelo | Tamaño | Velocidad | Calidad | Uso |
|--------|--------|-----------|---------|-----|
| nomic-embed-text | 250MB | ⚡⚡⚡ Rápido | ⭐⭐⭐ Buena | Recomendado |
| all-minilm | 26MB | ⚡⚡⚡ Muy rápido | ⭐⭐ Básica | Recursos limitados |
| mistral | 4GB | ⚡ Lento | ⭐⭐⭐⭐ Excelente | Máxima precisión |

