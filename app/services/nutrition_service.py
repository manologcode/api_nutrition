from sqlalchemy.orm import Session
from app.models.ingredient import Ingredient
from app.models.commercial_product import CommercialProduct
from app.models.dish_ingredient import DishIngredient
from app.models.dish import Dish
from typing import Dict, Optional

# Cooking method factors (multipliers for nutritional values)
COOKING_METHOD_FACTORS = {
    "boiled": {"calories": 1.0, "proteins": 0.95, "fats": 1.0, "carbs": 0.95},
    "fried": {"calories": 1.35, "proteins": 1.05, "fats": 1.5, "carbs": 1.05},
    "baked": {"calories": 0.95, "proteins": 1.0, "fats": 0.8, "carbs": 1.0},
    "steamed": {"calories": 1.0, "proteins": 1.0, "fats": 1.0, "carbs": 1.0},
    "grilled": {"calories": 0.98, "proteins": 1.0, "fats": 1.1, "carbs": 1.0},
    "raw": {"calories": 1.0, "proteins": 1.0, "fats": 1.0, "carbs": 1.0},
}

# Unit conversion factors (to grams)
UNIT_CONVERSIONS = {
    "g": 1.0,
    "ml": 1.0,  # Assuming 1ml ≈ 1g for most liquids
    "kg": 1000.0,
    "oz": 28.35,
    "lb": 453.592,
    "cup": 240.0,  # Standard US cup
    "tbsp": 15.0,  # Tablespoon
    "tsp": 5.0,   # Teaspoon
    "unit": 1.0,  # Generic unit
}


class NutritionService:
    """Service for calculating nutritional values of dishes."""
    
    @staticmethod
    def convert_to_grams(quantity: float, unit: Optional[str] = "g") -> float:
        """
        Convert quantity from any unit to grams.
        
        Args:
            quantity: Quantity value
            unit: Unit of measurement
            
        Returns:
            Quantity in grams
        """
        if not unit:
            unit = "g"
        
        conversion_factor = UNIT_CONVERSIONS.get(unit.lower(), 1.0)
        return quantity * conversion_factor
    
    @staticmethod
    def apply_cooking_method(
        calories: float,
        proteins: float,
        fats: float,
        carbs: float,
        cooking_method: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Apply cooking method factors to nutritional values.
        
        Args:
            calories: Caloric value
            proteins: Protein value
            fats: Fat value
            carbs: Carbohydrate value
            cooking_method: Cooking method name
            
        Returns:
            Dictionary with adjusted nutritional values
        """
        if not cooking_method:
            cooking_method = "raw"
        
        factors = COOKING_METHOD_FACTORS.get(cooking_method.lower(), COOKING_METHOD_FACTORS["raw"])
        
        return {
            "calories": calories * factors["calories"],
            "proteins": proteins * factors["proteins"],
            "fats": fats * factors["fats"],
            "carbs": carbs * factors["carbs"],
        }
    
    @staticmethod
    def calculate_ingredient_nutrition(
        quantity: float,
        unit: Optional[str],
        ingredient: Ingredient,
        cooking_method: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Calculate nutritional values for a specific quantity of ingredient.
        
        Args:
            quantity: Quantity of ingredient
            unit: Unit of measurement
            ingredient: Ingredient object
            cooking_method: Cooking method applied
            
        Returns:
            Dictionary with total nutritional values
        """
        # Convert to grams
        grams = NutritionService.convert_to_grams(quantity, unit)
        
        # Calculate per quantity
        calories = ingredient.calories_per_100g * (grams / 100)
        proteins = ingredient.proteins_per_100g * (grams / 100)
        fats = ingredient.fats_per_100g * (grams / 100)
        carbs = ingredient.carbs_per_100g * (grams / 100)
        
        # Apply cooking method
        adjusted = NutritionService.apply_cooking_method(
            calories, proteins, fats, carbs, cooking_method
        )
        
        return adjusted
    
    @staticmethod
    def calculate_dish_nutrition(db: Session, dish_id: int) -> Dict[str, float]:
        """
        Calculate total nutritional values for a complete dish.
        
        Args:
            db: Database session
            dish_id: Dish ID
            
        Returns:
            Dictionary with total and per-serving nutritional values
        """
        dish = db.query(Dish).filter(Dish.id == dish_id).first()
        if not dish:
            return None
        
        dish_ingredients = db.query(DishIngredient).filter(
            DishIngredient.dish_id == dish_id
        ).all()
        
        total_calories = 0.0
        total_proteins = 0.0
        total_fats = 0.0
        total_carbs = 0.0
        
        for di in dish_ingredients:
            ingredient = di.ingredient
            if ingredient:
                nutrition = NutritionService.calculate_ingredient_nutrition(
                    di.quantity,
                    di.unit,
                    ingredient,
                    di.cooking_method
                )
                
                total_calories += nutrition.get("calories", 0)
                total_proteins += nutrition.get("proteins", 0)
                total_fats += nutrition.get("fats", 0)
                total_carbs += nutrition.get("carbs", 0)
        
        # Update totals in dish table
        dish.calories_total = round(total_calories, 2)
        dish.proteins_total = round(total_proteins, 2)
        dish.fats_total = round(total_fats, 2)
        dish.carbs_total = round(total_carbs, 2)
        
        db.commit()
        
        # Calculate per serving
        servings = dish.servings_base or 1
        
        return {
            "dish_id": dish_id,
            "dish_name": dish.name,
            "servings_base": servings,
            "total_calories": round(total_calories, 2),
            "total_proteins": round(total_proteins, 2),
            "total_fats": round(total_fats, 2),
            "total_carbs": round(total_carbs, 2),
            "calories_per_serving": round(total_calories / servings, 2),
            "proteins_per_serving": round(total_proteins / servings, 2),
            "fats_per_serving": round(total_fats / servings, 2),
            "carbs_per_serving": round(total_carbs / servings, 2),
        }
