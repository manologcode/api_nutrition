#!/bin/bash

# Script para configurar y probar el panel de admin
# Uso: bash scripts/setup_admin.sh

echo "🔐 Configuración del Panel de Administración"
echo "=============================================="
echo ""

# Verificar que estamos en el directorio correcto
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Ejecuta este script desde la raíz del proyecto"
    exit 1
fi

# Crear archivo .env si no existe
if [ ! -f ".env" ]; then
    echo "📝 Creando archivo .env..."
    cp .env.example .env
    echo "✅ Archivo .env creado"
    echo "   Edita .env con tus credenciales antes de continuar"
    echo ""
fi

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt
echo "✅ Dependencias instaladas"
echo ""

# Verificar estructura de directorios
echo "🗂️  Verificando estructura..."
if [ ! -d "app/templates" ]; then
    echo "❌ Error: Falta el directorio app/templates"
    exit 1
fi

if [ ! -f "app/templates/login.html" ] || [ ! -f "app/templates/dashboard.html" ]; then
    echo "❌ Error: Faltan las plantillas HTML"
    exit 1
fi

echo "✅ Estructura verificada"
echo ""

# Mostrar información de acceso
echo "🎉 ¡Panel de Admin Configurado!"
echo ""
echo "📌 Información de Acceso:"
echo "   URL: http://localhost:8000/admin/login"
echo ""
echo "🔑 Credenciales (desde .env):"
grep "ADMIN_USERNAME" .env
grep "ADMIN_PASSWORD" .env
echo ""
echo "🚀 Para iniciar el servidor:"
echo "   docker compose up -d"
echo "   O: uvicorn app.main:app --reload"
echo ""
echo "📚 Documentación: ADMIN_PANEL.md"
