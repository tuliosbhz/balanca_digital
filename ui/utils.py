import requests
from typing import Optional, List, Dict

# API base URL
API_BASE_URL = "http://127.0.0.1:8000"


def check_api_connection():
    """Check if API is accessible"""
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=2)
        return response.status_code == 200
    except:
        return False


# ==================== Ingredients ====================

def get_ingredients(include_inactive: bool = False):
    """Get all ingredients"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/ingredients",
            params={"include_inactive": include_inactive}
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get ingredients: {str(e)}")


def create_ingredient(name: str, base_unit: str):
    """Create a new ingredient"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/ingredients",
            json={"name": name, "base_unit": base_unit}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            raise Exception(e.response.json().get("detail", "Bad request"))
        raise Exception(f"Failed to create ingredient: {str(e)}")


def update_ingredient(ingredient_id: int, name: Optional[str] = None, 
                     base_unit: Optional[str] = None, is_active: Optional[bool] = None):
    """Update an ingredient"""
    try:
        data = {}
        if name is not None:
            data["name"] = name
        if base_unit is not None:
            data["base_unit"] = base_unit
        if is_active is not None:
            data["is_active"] = is_active
        
        response = requests.put(
            f"{API_BASE_URL}/ingredients/{ingredient_id}",
            json=data
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code in [400, 404]:
            raise Exception(e.response.json().get("detail", "Request failed"))
        raise Exception(f"Failed to update ingredient: {str(e)}")


def delete_ingredient(ingredient_id: int):
    """Delete an ingredient (soft delete)"""
    try:
        response = requests.delete(f"{API_BASE_URL}/ingredients/{ingredient_id}")
        response.raise_for_status()
        return True
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            raise Exception(e.response.json().get("detail", "Ingredient not found"))
        raise Exception(f"Failed to delete ingredient: {str(e)}")


def get_ingredient_prices(ingredient_id: int):
    """Get all prices for an ingredient"""
    try:
        response = requests.get(f"{API_BASE_URL}/ingredients/{ingredient_id}/prices")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get prices: {str(e)}")


def create_ingredient_price(ingredient_id: int, pack_price: float, pack_quantity: float,
                           pack_unit: str, price_type: str, supplier_name: Optional[str] = None):
    """Create a new price for an ingredient"""
    try:
        data = {
            "pack_price": pack_price,
            "pack_quantity": pack_quantity,
            "pack_unit": pack_unit,
            "price_type": price_type
        }
        if supplier_name:
            data["supplier_name"] = supplier_name
        
        response = requests.post(
            f"{API_BASE_URL}/ingredients/{ingredient_id}/prices",
            json=data
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            raise Exception(e.response.json().get("detail", "Bad request"))
        raise Exception(f"Failed to create price: {str(e)}")


# ==================== Products ====================

def get_products(include_inactive: bool = False, mode: str = "current"):
    """Get all products with calculated costs"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/products",
            params={"include_inactive": include_inactive, "mode": mode}
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get products: {str(e)}")


def create_product(name: str):
    """Create a new product"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/products",
            json={"name": name}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            raise Exception(e.response.json().get("detail", "Bad request"))
        raise Exception(f"Failed to create product: {str(e)}")


def update_product(product_id: int, name: Optional[str] = None, 
                  is_active: Optional[bool] = None):
    """Update a product"""
    try:
        data = {}
        if name is not None:
            data["name"] = name
        if is_active is not None:
            data["is_active"] = is_active
        
        response = requests.put(
            f"{API_BASE_URL}/products/{product_id}",
            json=data
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code in [400, 404]:
            raise Exception(e.response.json().get("detail", "Request failed"))
        raise Exception(f"Failed to update product: {str(e)}")


# ==================== Recipes ====================

def get_product_recipe(product_id: int):
    """Get recipe for a product"""
    try:
        response = requests.get(f"{API_BASE_URL}/products/{product_id}/recipe")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get recipe: {str(e)}")


def update_product_recipe(product_id: int, items: List[Dict]):
    """Update recipe for a product"""
    try:
        response = requests.put(
            f"{API_BASE_URL}/products/{product_id}/recipe",
            json={"items": items}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            raise Exception(e.response.json().get("detail", "Bad request"))
        raise Exception(f"Failed to update recipe: {str(e)}")


# ==================== Cost Calculations ====================

def get_product_cost(product_id: int, mode: str = "current"):
    """Get cost breakdown for a product"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/products/{product_id}/cost",
            params={"mode": mode}
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get product cost: {str(e)}")


def get_costs_summary(mode: str = "current"):
    """Get cost summary for all products"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/costs/summary",
            params={"mode": mode}
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get cost summary: {str(e)}")
