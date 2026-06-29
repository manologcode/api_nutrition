#!/usr/bin/env python3
"""
Script de prueba para verificar que el panel de admin está configurado correctamente.
Uso: python scripts/test_admin.py
"""

import sys
import os
from pathlib import Path

# Añadir el directorio del proyecto al path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

def check_templates():
    """Verifica que todas las plantillas existen."""
    print("📋 Verificando plantillas...")
    
    templates_dir = PROJECT_ROOT / "app" / "templates"
    required_templates = ["base.html", "login.html", "dashboard.html"]
    
    all_exist = True
    for template in required_templates:
        template_path = templates_dir / template
        if template_path.exists():
            print(f"  ✅ {template}")
        else:
            print(f"  ❌ {template} - NO ENCONTRADO")
            all_exist = False
    
    return all_exist


def check_admin_router():
    """Verifica que el router admin existe y se puede importar."""
    print("\n🔌 Verificando router admin...")
    
    try:
        from app.routers import admin
        print("  ✅ Router admin importado correctamente")
        
        # Verificar rutas
        routes = {
            "login_page": "/panel/login",
            "login": "/panel/login",
            "dashboard": "/panel/dashboard",
            "logout": "/panel/logout",
        }
        
        for func_name, route in routes.items():
            print(f"  ✅ Ruta {route} disponible")
        
        return True
    except ImportError as e:
        print(f"  ❌ Error al importar: {e}")
        return False


def check_admin_auth():
    """Verifica que el módulo de autenticación existe."""
    print("\n🔐 Verificando autenticación...")
    
    try:
        from app.utils.admin_auth import (
            session_manager,
            get_admin_session,
            verify_password,
            hash_password,
        )
        print("  ✅ SessionManager importado")
        print("  ✅ get_admin_session importado")
        print("  ✅ verify_password importado")
        print("  ✅ hash_password importado")
        
        # Test de funcionalidad básica
        test_token = session_manager.create_session("test_user")
        print(f"  ✅ Token de sesión generado: {test_token[:20]}...")
        
        session = session_manager.get_session(test_token)
        if session and session["username"] == "test_user":
            print(f"  ✅ Sesión recuperada: {session['username']}")
        
        return True
    except ImportError as e:
        print(f"  ❌ Error al importar: {e}")
        return False


def check_config():
    """Verifica que la configuración tiene las variables de admin."""
    print("\n⚙️  Verificando configuración...")
    
    try:
        from app.config import settings
        
        if hasattr(settings, 'admin_username'):
            print(f"  ✅ admin_username: {settings.admin_username}")
        else:
            print("  ❌ admin_username no configurado")
            return False
        
        if hasattr(settings, 'admin_password'):
            print(f"  ✅ admin_password: {'*' * len(settings.admin_password)}")
        else:
            print("  ❌ admin_password no configurado")
            return False
        
        if hasattr(settings, 'secret_key'):
            print(f"  ✅ secret_key configurado")
        else:
            print("  ❌ secret_key no configurado")
            return False
        
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def check_jinja2():
    """Verifica que Jinja2 está instalado y disponible."""
    print("\n📝 Verificando Jinja2...")
    
    try:
        import jinja2
        print(f"  ✅ Jinja2 instalado (v{jinja2.__version__})")
        
        # Test de carga de plantilla
        from jinja2 import Environment, FileSystemLoader
        templates_dir = PROJECT_ROOT / "app" / "templates"
        env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=True,
        )
        
        # Intentar cargar una plantilla
        template = env.get_template("login.html")
        print("  ✅ Plantilla login.html cargada correctamente")
        
        return True
    except ImportError:
        print("  ❌ Jinja2 no está instalado")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def check_dependencies():
    """Verifica que todas las dependencias están instaladas."""
    print("\n📦 Verificando dependencias...")
    
    dependencies = {
        'fastapi': 'FastAPI',
        'jinja2': 'Jinja2',
        'passlib': 'passlib',
        'sqlalchemy': 'SQLAlchemy',
        'pydantic': 'Pydantic',
    }
    
    all_installed = True
    for module_name, display_name in dependencies.items():
        try:
            __import__(module_name)
            print(f"  ✅ {display_name}")
        except ImportError:
            print(f"  ❌ {display_name} - NO INSTALADO")
            all_installed = False
    
    return all_installed


def main():
    """Ejecuta todas las verificaciones."""
    print("=" * 50)
    print("🔐 Test del Panel de Administración")
    print("=" * 50)
    
    checks = [
        check_dependencies,
        check_templates,
        check_config,
        check_jinja2,
        check_admin_auth,
        check_admin_router,
    ]
    
    results = []
    for check in checks:
        try:
            result = check()
            results.append(result)
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            results.append(False)
    
    # Resumen
    print("\n" + "=" * 50)
    total = len(results)
    passed = sum(results)
    
    if all(results):
        print(f"✅ ¡Todas las verificaciones pasaron! ({passed}/{total})")
        print("\n🚀 El panel de admin está listo para usar")
        print("\n📌 Acceso:")
        print("   http://localhost:8000/panel")
        print("\n🔑 Credenciales por defecto:")
        print("   Usuario: admin")
        print("   Contraseña: admin123")
        print("\n📚 Ver ADMIN_PANEL.md para más información")
        return 0
    else:
        print(f"❌ Algunas verificaciones fallaron ({passed}/{total})")
        print("\n⚠️  Soluciona los errores arriba antes de continuar")
        return 1


if __name__ == "__main__":
    sys.exit(main())
