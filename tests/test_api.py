from tests.conftest import client


def test_health_check():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Commercial Nutrition API"


def test_root_endpoint():
    """Test the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "docs" in data


def test_create_ingredient():
    """Test creating an ingredient."""
    ingredient_data = {
        "name": "Pechuga de pollo",
        "calories_per_100g": 165,
        "proteins_per_100g": 31,
        "fats_per_100g": 3.6,
        "carbs_per_100g": 0,
        "category": "proteína"
    }
    response = client.post("/api/v1/ingredients", json=ingredient_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Pechuga de pollo"
    assert data["calories_per_100g"] == 165
    assert "id" in data


def test_list_ingredients():
    """Test listing ingredients."""
    # Create an ingredient first
    ingredient_data = {
        "name": "Zanahoria",
        "calories_per_100g": 41,
        "proteins_per_100g": 0.9,
        "fats_per_100g": 0.2,
        "carbs_per_100g": 10,
        "category": "verdura"
    }
    client.post("/api/v1/ingredients", json=ingredient_data)
    
    # List ingredients
    response = client.get("/api/v1/ingredients")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0


def test_create_dish():
    """Test creating a dish."""
    dish_data = {
        "name": "Pollo al Horno",
        "description": "Pechuga de pollo cocinada en horno",
        "servings_base": 2,
        "difficulty": "fácil",
        "dish_type": "main",
        "season": "verano",
        "prep_time_minutes": 10,
        "cook_time_minutes": 25,
        "ingredients": [],
        "steps": []
    }
    response = client.post("/api/v1/dishes", json=dish_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Pollo al Horno"
    assert data["servings_base"] == 2
    assert "id" in data


def test_create_commercial_product():
    """Test creating a commercial product."""
    product_data = {
        "name": "Pechuga de Pollo Campero",
        "brand": "Montesano",
        "supermarket": "Mercadona",
        "category": "Carnes",
        "price_eur": 5.99,
        "calories_per_100g": 160,
        "proteins_per_100g": 30,
        "fats_per_100g": 4,
        "carbs_per_100g": 0
    }
    response = client.post("/api/v1/commercial-products", json=product_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Pechuga de Pollo Campero"
    assert data["supermarket"] == "Mercadona"
    assert "id" in data


def test_get_supermarkets():
    """Test getting list of supermarkets."""
    # Create a commercial product first
    product_data = {
        "name": "Producto Test",
        "supermarket": "Carrefour",
        "calories_per_100g": 100,
        "proteins_per_100g": 10,
        "fats_per_100g": 5,
        "carbs_per_100g": 15
    }
    client.post("/api/v1/commercial-products", json=product_data)
    
    # Get supermarkets
    response = client.get("/api/v1/commercial-products/supermarkets/list")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
