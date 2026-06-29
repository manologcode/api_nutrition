from fastapi import APIRouter, Request, Response, Depends, HTTPException, status, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Environment, FileSystemLoader
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import datetime
import os

from app.config import settings
from app.database import get_db
from app.utils.admin_auth import (
    verify_password,
    session_manager,
    get_admin_session,
)
from app.models.ingredient import Ingredient
from app.models.commercial_product import CommercialProduct
from app.models.dish import Dish
from app.models.dish_ingredient import DishIngredient
from app.models.dish_step import DishStep

# Configurar Jinja2
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")

jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=True,
)

# Router sin incluir en documentación automática
router = APIRouter(prefix="/panel", tags=["admin"], include_in_schema=False)


def get_database_stats(db: Session) -> dict:
    """Obtiene estadísticas de la base de datos."""
    
    # Contar ingredientes
    total_ingredients = db.query(Ingredient).count()
    
    # Ingredientes por categoría
    ingredients_by_category = db.query(
        Ingredient.category,
        func.count(Ingredient.id)
    ).group_by(Ingredient.category).all()
    
    # Contar productos
    total_products = db.query(CommercialProduct).count()
    
    # Productos por supermercado con embeddings
    supermarkets = db.query(
        CommercialProduct.supermarket,
        func.count(CommercialProduct.id),
        func.count(
            case(
                (CommercialProduct.name_embedding != None, 1)
            )
        ),
        func.count(
            case(
                (CommercialProduct.name_embedding == None, 1)
            )
        )
    ).group_by(CommercialProduct.supermarket).all()
    
    # Contar embeddings
    embeddings_count = db.query(CommercialProduct).filter(
        CommercialProduct.name_embedding != None
    ).count()
    
    # Contar platos
    total_dishes = db.query(Dish).count()
    
    # Info de platos
    dishes_info = []
    if total_dishes > 0:
        dishes = db.query(Dish).all()
        for dish in dishes:
            ingredients_count = db.query(DishIngredient).filter(
                DishIngredient.dish_id == dish.id
            ).count()
            steps_count = db.query(DishStep).filter(
                DishStep.dish_id == dish.id
            ).count()
            dishes_info.append({
                "id": dish.id,
                "name": dish.name,
                "ingredients_count": ingredients_count,
                "steps_count": steps_count,
            })
    
    return {
        "total_ingredients": total_ingredients,
        "total_products": total_products,
        "total_dishes": total_dishes,
        "ingredients_by_category": ingredients_by_category,
        "supermarkets": supermarkets,
        "dishes_info": dishes_info,
        "embeddings_count": embeddings_count,
    }


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, error_message: str = None):
    """Página de login."""
    template = jinja_env.get_template("login.html")
    content = template.render(error_message=error_message)
    return content


@router.post("/login")
async def login(
    username: str = Form(...),
    password: str = Form(...),
):
    """Procesar login del administrador."""
    
    # Verificar credenciales
    if username != settings.admin_username or password != settings.admin_password:
        # Redirigir a login con mensaje de error
        return RedirectResponse(
            url="/panel/login?error=Credenciales%20inválidas",
            status_code=status.HTTP_303_SEE_OTHER
        )
    
    # Crear sesión
    token = session_manager.create_session(username)
    
    # Redirigir al dashboard con cookie de sesión
    response = RedirectResponse(
        url="/panel/dashboard",
        status_code=status.HTTP_303_SEE_OTHER
    )
    response.set_cookie(
        key="admin_session",
        value=token,
        max_age=86400,  # 24 horas
        httponly=True,
        secure=False,  # Cambiar a True en producción con HTTPS
    )
    
    return response


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: Session = Depends(get_db),
):
    """Dashboard de administración."""
    
    # Verificar sesión
    try:
        session = get_admin_session(request)
    except HTTPException:
        return RedirectResponse(url="/panel/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Obtener estadísticas
    stats = get_database_stats(db)
    last_updated = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    
    # Renderizar template
    template = jinja_env.get_template("dashboard.html")
    content = template.render(
        stats=stats,
        last_updated=last_updated,
    )
    
    return content


@router.get("/logout")
async def logout(request: Request):
    """Logout del administrador."""
    
    # Obtener token de sesión
    token = request.cookies.get("admin_session")
    if token:
        session_manager.delete_session(token)
    
    # Redirigir a login
    response = RedirectResponse(
        url="/panel/login",
        status_code=status.HTTP_303_SEE_OTHER
    )
    response.delete_cookie("admin_session")
    
    return response


@router.get("/")
async def admin_redirect():
    """Redirigir /panel a /panel/dashboard."""
    return RedirectResponse(url="/panel/dashboard", status_code=status.HTTP_303_SEE_OTHER)
