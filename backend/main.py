from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field, validator
from datetime import datetime
from decimal import Decimal

from backend.database import get_db, init_db
from backend.services import (
    IngredientService, IngredientPriceService, ProductService, 
    RecipeService, CostCalculationService
)
from backend.models import UnitEnum, PriceTypeEnum

# Initialize FastAPI app
app = FastAPI(
    title="Restaurant Cost Calculator API",
    description="API for calculating product costs based on ingredient prices",
    version="1.0.0"
)

# CORS middleware for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()


# ==================== Pydantic Models ====================

class IngredientCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    base_unit: str = Field(..., pattern="^(g|ml|unit)$")
    
    @validator('base_unit')
    def validate_unit(cls, v):
        if v not in ['g', 'ml', 'unit']:
            raise ValueError('Unit must be one of: g, ml, unit')
        return v


class IngredientUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    base_unit: Optional[str] = Field(None, pattern="^(g|ml|unit)$")
    is_active: Optional[bool] = None
    
    @validator('base_unit')
    def validate_unit(cls, v):
        if v is not None and v not in ['g', 'ml', 'unit']:
            raise ValueError('Unit must be one of: g, ml, unit')
        return v


class IngredientResponse(BaseModel):
    id: int
    name: str
    base_unit: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class IngredientPriceCreate(BaseModel):
    pack_price: float = Field(..., ge=0)
    pack_quantity: float = Field(..., gt=0)
    pack_unit: str = Field(..., pattern="^(g|ml|unit)$")
    price_type: str = Field(..., pattern="^(current|reference)$")
    supplier_name: Optional[str] = None
    
    @validator('pack_unit')
    def validate_pack_unit(cls, v):
        if v not in ['g', 'ml', 'unit']:
            raise ValueError('Pack unit must be one of: g, ml, unit')
        return v
    
    @validator('price_type')
    def validate_price_type(cls, v):
        if v not in ['current', 'reference']:
            raise ValueError('Price type must be one of: current, reference')
        return v


class IngredientPriceResponse(BaseModel):
    id: int
    ingredient_id: int
    supplier_name: Optional[str]
    pack_price: float
    pack_quantity: float
    pack_unit: str
    unit_cost: float
    price_type: str
    effective_from: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    is_active: Optional[bool] = None


class ProductResponse(BaseModel):
    id: int
    name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    calculated_cost: Optional[float] = None
    
    class Config:
        from_attributes = True


class RecipeItemInput(BaseModel):
    ingredient_id: int
    quantity: float = Field(..., gt=0)
    unit: str = Field(..., pattern="^(g|ml|unit)$")
    
    @validator('unit')
    def validate_unit(cls, v):
        if v not in ['g', 'ml', 'unit']:
            raise ValueError('Unit must be one of: g, ml, unit')
        return v


class RecipeItemResponse(BaseModel):
    id: int
    product_id: int
    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: str
    
    class Config:
        from_attributes = True


class RecipeUpdate(BaseModel):
    items: List[RecipeItemInput]


# ==================== API Endpoints ====================

# --- Ingredients ---

@app.get("/ingredients", response_model=List[IngredientResponse])
def get_ingredients(
    include_inactive: bool = False,
    db: Session = Depends(get_db)
):
    """Get all ingredients"""
    ingredients = IngredientService.get_all(db, include_inactive)
    return ingredients


@app.post("/ingredients", response_model=IngredientResponse, status_code=201)
def create_ingredient(
    ingredient: IngredientCreate,
    db: Session = Depends(get_db)
):
    """Create a new ingredient"""
    try:
        return IngredientService.create(db, ingredient.name, ingredient.base_unit)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/ingredients/{ingredient_id}", response_model=IngredientResponse)
def update_ingredient(
    ingredient_id: int,
    ingredient: IngredientUpdate,
    db: Session = Depends(get_db)
):
    """Update an ingredient"""
    try:
        return IngredientService.update(
            db, ingredient_id, 
            name=ingredient.name,
            base_unit=ingredient.base_unit,
            is_active=ingredient.is_active
        )
    except ValueError as e:
        raise HTTPException(status_code=404 if "not found" in str(e) else 400, detail=str(e))

@app.delete("/ingredients/{ingredient_id}", status_code=204)
def delete_ingredient(
    ingredient_id: int,
    db: Session = Depends(get_db)
):
    """Delete an ingredient (soft delete by setting is_active=False)"""
    try:
        IngredientService.update(db, ingredient_id, is_active=False)
        return None
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/ingredients/{ingredient_id}/prices", response_model=List[IngredientPriceResponse])
def get_ingredient_prices(
    ingredient_id: int,
    db: Session = Depends(get_db)
):
    """Get all prices for an ingredient"""
    prices = IngredientPriceService.get_prices(db, ingredient_id)
    return prices


@app.post("/ingredients/{ingredient_id}/prices", response_model=IngredientPriceResponse, status_code=201)
def create_ingredient_price(
    ingredient_id: int,
    price: IngredientPriceCreate,
    db: Session = Depends(get_db)
):
    """Create a new price for an ingredient"""
    try:
        return IngredientPriceService.create_price(
            db, ingredient_id,
            pack_price=price.pack_price,
            pack_quantity=price.pack_quantity,
            pack_unit=price.pack_unit,
            price_type=price.price_type,
            supplier_name=price.supplier_name
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- Products ---

@app.get("/products", response_model=List[ProductResponse])
def get_products(
    include_inactive: bool = False,
    mode: str = Query("current", pattern="^(current|reference)$"),
    db: Session = Depends(get_db)
):
    """Get all products with calculated costs"""
    products = ProductService.get_all(db, include_inactive)
    
    # Add calculated costs
    result = []
    for product in products:
        try:
            cost_data = CostCalculationService.calculate_product_cost(db, product.id, mode)
            product_dict = {
                "id": product.id,
                "name": product.name,
                "is_active": product.is_active,
                "created_at": product.created_at,
                "updated_at": product.updated_at,
                "calculated_cost": cost_data['total_cost']
            }
            result.append(product_dict)
        except Exception:
            # If cost calculation fails, return product without cost
            product_dict = {
                "id": product.id,
                "name": product.name,
                "is_active": product.is_active,
                "created_at": product.created_at,
                "updated_at": product.updated_at,
                "calculated_cost": None
            }
            result.append(product_dict)
    
    return result


@app.post("/products", response_model=ProductResponse, status_code=201)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):
    """Create a new product"""
    try:
        new_product = ProductService.create(db, product.name)
        return {
            "id": new_product.id,
            "name": new_product.name,
            "is_active": new_product.is_active,
            "created_at": new_product.created_at,
            "updated_at": new_product.updated_at,
            "calculated_cost": None
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db)
):
    """Update a product"""
    try:
        updated_product = ProductService.update(
            db, product_id,
            name=product.name,
            is_active=product.is_active
        )
        return {
            "id": updated_product.id,
            "name": updated_product.name,
            "is_active": updated_product.is_active,
            "created_at": updated_product.created_at,
            "updated_at": updated_product.updated_at,
            "calculated_cost": None
        }
    except ValueError as e:
        raise HTTPException(status_code=404 if "not found" in str(e) else 400, detail=str(e))


# --- Recipes ---

@app.get("/products/{product_id}/recipe")
def get_product_recipe(
    product_id: int,
    db: Session = Depends(get_db)
):
    """Get recipe for a product"""
    recipe_items = RecipeService.get_recipe(db, product_id)
    
    result = []
    for item in recipe_items:
        result.append({
            "id": item.id,
            "product_id": item.product_id,
            "ingredient_id": item.ingredient_id,
            "ingredient_name": item.ingredient.name,
            "quantity": float(item.quantity),
            "unit": item.unit.value
        })
    
    return result


@app.put("/products/{product_id}/recipe")
def update_product_recipe(
    product_id: int,
    recipe: RecipeUpdate,
    db: Session = Depends(get_db)
):
    """Replace full recipe for a product"""
    try:
        items_data = [
            {
                'ingredient_id': item.ingredient_id,
                'quantity': item.quantity,
                'unit': item.unit
            }
            for item in recipe.items
        ]
        
        recipe_items = RecipeService.replace_recipe(db, product_id, items_data)
        
        result = []
        for item in recipe_items:
            result.append({
                "id": item.id,
                "product_id": item.product_id,
                "ingredient_id": item.ingredient_id,
                "ingredient_name": item.ingredient.name,
                "quantity": float(item.quantity),
                "unit": item.unit.value
            })
        
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- Cost Calculations ---

@app.get("/products/{product_id}/cost")
def get_product_cost(
    product_id: int,
    mode: str = Query("current", pattern="^(current|reference)$"),
    db: Session = Depends(get_db)
):
    """Get cost breakdown for a product"""
    try:
        return CostCalculationService.calculate_product_cost(db, product_id, mode)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/costs/summary")
def get_costs_summary(
    mode: str = Query("current", pattern="^(current|reference)$"),
    db: Session = Depends(get_db)
):
    """Get cost summary for all products with grand total"""
    return CostCalculationService.calculate_all_costs(db, mode)


# --- Health Check ---

@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "message": "Restaurant Cost Calculator API",
        "version": "1.0.0",
        "status": "running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
