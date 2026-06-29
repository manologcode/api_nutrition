#!/bin/bash
set -e

# Este script se ejecuta como punto de entrada de PostgreSQL
# Asegura que las extensiones se carguen correctamente

# Ejecutar el entrypoint por defecto de PostgreSQL
exec docker-entrypoint.sh "$@"
