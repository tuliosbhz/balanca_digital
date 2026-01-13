from sqlalchemy.orm import Session
from sqlalchemy import and_
from backend.models import Ingredient, IngredientPrice, Product, RecipeItem, UnitEnum, PriceTypeEnum
from decimal import Decimal
from datetime import datetime
from typing import List, Dict, Optional


class IngredientService:
    """Service for ingredient operations"""
    
    @staticmethod
    def get_all(db: Session, include_inactive: bool = False):
        query = db.query(Ingredient)
        if not include_inactive:
            query = query.filter(Ingredient.is_active == True)
        return query.all()
    
    @staticmethod
    def get_by_id(db: Session, ingredient_id: int):
        return db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    
    @staticmethod
    def create(db: Session, name: str, base_unit: str):
        # Check for duplicate name
        existing = db.query(Ingredient).filter(Ingredient.name == name).first()
        if existing:
            raise ValueError(f"Ingredient with name '{name}' already exists")
        
        ingredient = Ingredient(
            name=name,
            base_unit=UnitEnum[base_unit],
            is_active=True
        )
        db.add(ingredient)
        db.commit()
        db.refresh(ingredient)
        return ingredient
    
    @staticmethod
    def update(db: Session, ingredient_id: int, name: Optional[str] = None, 
               base_unit: Optional[str] = None, is_active: Optional[bool] = None):
        ingredient = IngredientService.get_by_id(db, ingredient_id)
        if not ingredient:
            raise ValueError(f"Ingredient with id {ingredient_id} not found")
        
        if name is not None:
            # Check for duplicate name
            existing = db.query(Ingredient).filter(
                and_(Ingredient.name == name, Ingredient.id != ingredient_id)
            ).first()
            if existing:
                raise ValueError(f"Ingredient with name '{name}' already exists")
            ingredient.name = name
        
        if base_unit is not None:
            ingredient.base_unit = UnitEnum[base_unit]
        
        if is_active is not None:
            ingredient.is_active = is_active
        
        ingredient.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(ingredient)
        return ingredient


class IngredientPriceService:
    """Service for ingredient price operations"""
    
    @staticmethod
    def get_prices(db: Session, ingredient_id: int):
        return db.query(IngredientPrice).filter(
            IngredientPrice.ingredient_id == ingredient_id
        ).order_by(IngredientPrice.effective_from.desc()).all()
    
    @staticmethod
    def get_active_price(db: Session, ingredient_id: int, price_type: str):
        """Get the active price for an ingredient by type"""
        return db.query(IngredientPrice).filter(
            and_(
                IngredientPrice.ingredient_id == ingredient_id,
                IngredientPrice.price_type == PriceTypeEnum[price_type],
                IngredientPrice.is_active == True
            )
        ).first()
    
    @staticmethod
    def create_price(db: Session, ingredient_id: int, pack_price: float, pack_quantity: float,
                    pack_unit: str, price_type: str, supplier_name: Optional[str] = None):
        """Create a new price and deactivate previous active price of same type"""
        
        # Validate ingredient exists
        ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
        if not ingredient:
            raise ValueError(f"Ingredient with id {ingredient_id} not found")
        
        # Validate positive values
        if pack_price < 0:
            raise ValueError("Pack price must be non-negative")
        if pack_quantity <= 0:
            raise ValueError("Pack quantity must be positive")
        
        # Calculate unit cost
        unit_cost = Decimal(str(pack_price)) / Decimal(str(pack_quantity))
        
        # Deactivate previous active price of same type
        previous_active = IngredientPriceService.get_active_price(db, ingredient_id, price_type)
        if previous_active:
            previous_active.is_active = False
        
        # Create new price
        price = IngredientPrice(
            ingredient_id=ingredient_id,
            supplier_name=supplier_name,
            pack_price=Decimal(str(pack_price)),
            pack_quantity=Decimal(str(pack_quantity)),
            pack_unit=UnitEnum[pack_unit],
            unit_cost=unit_cost,
            price_type=PriceTypeEnum[price_type],
            effective_from=datetime.utcnow(),
            is_active=True
        )
        db.add(price)
        db.commit()
        db.refresh(price)
        return price


class ProductService:
    """Service for product operations"""
    
    @staticmethod
    def get_all(db: Session, include_inactive: bool = False):
        query = db.query(Product)
        if not include_inactive:
            query = query.filter(Product.is_active == True)
        return query.all()
    
    @staticmethod
    def get_by_id(db: Session, product_id: int):
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def create(db: Session, name: str):
        # Check for duplicate name
        existing = db.query(Product).filter(Product.name == name).first()
        if existing:
            raise ValueError(f"Product with name '{name}' already exists")
        
        product = Product(
            name=name,
            is_active=True
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return product
    
    @staticmethod
    def update(db: Session, product_id: int, name: Optional[str] = None, 
               is_active: Optional[bool] = None):
        product = ProductService.get_by_id(db, product_id)
        if not product:
            raise ValueError(f"Product with id {product_id} not found")
        
        if name is not None:
            # Check for duplicate name
            existing = db.query(Product).filter(
                and_(Product.name == name, Product.id != product_id)
            ).first()
            if existing:
                raise ValueError(f"Product with name '{name}' already exists")
            product.name = name
        
        if is_active is not None:
            product.is_active = is_active
        
        product.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(product)
        return product


class RecipeService:
    """Service for recipe operations"""
    
    @staticmethod
    def get_recipe(db: Session, product_id: int):
        """Get all recipe items for a product"""
        return db.query(RecipeItem).filter(
            RecipeItem.product_id == product_id
        ).all()
    
    @staticmethod
    def replace_recipe(db: Session, product_id: int, items: List[Dict]):
        """Replace entire recipe for a product"""
        
        # Validate product exists
        product = ProductService.get_by_id(db, product_id)
        if not product:
            raise ValueError(f"Product with id {product_id} not found")
        
        # Delete existing recipe items
        db.query(RecipeItem).filter(RecipeItem.product_id == product_id).delete()
        
        # Add new recipe items
        for item in items:
            ingredient_id = item['ingredient_id']
            quantity = item['quantity']
            unit = item['unit']
            
            # Validate ingredient exists
            ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
            if not ingredient:
                raise ValueError(f"Ingredient with id {ingredient_id} not found")
            
            # Validate unit matches ingredient base unit (MVP requirement)
            if ingredient.base_unit.value != unit:
                raise ValueError(
                    f"Unit '{unit}' does not match ingredient base unit '{ingredient.base_unit.value}'"
                )
            
            # Validate quantity
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
            
            recipe_item = RecipeItem(
                product_id=product_id,
                ingredient_id=ingredient_id,
                quantity=Decimal(str(quantity)),
                unit=UnitEnum[unit]
            )
            db.add(recipe_item)
        
        db.commit()
        return RecipeService.get_recipe(db, product_id)


class CostCalculationService:
    """Service for cost calculations"""
    
    @staticmethod
    def calculate_product_cost(db: Session, product_id: int, mode: str = "current"):
        """Calculate cost for a single product with breakdown"""
        
        product = ProductService.get_by_id(db, product_id)
        if not product:
            raise ValueError(f"Product with id {product_id} not found")
        
        recipe_items = RecipeService.get_recipe(db, product_id)
        
        breakdown = []
        total_cost = Decimal('0')
        
        for item in recipe_items:
            # Get active price for ingredient
            price = IngredientPriceService.get_active_price(db, item.ingredient_id, mode)
            
            if price:
                item_cost = item.quantity * price.unit_cost
                total_cost += item_cost
                
                breakdown.append({
                    'ingredient_id': item.ingredient_id,
                    'ingredient_name': item.ingredient.name,
                    'quantity': float(item.quantity),
                    'unit': item.unit.value,
                    'unit_cost': float(price.unit_cost),
                    'item_cost': float(item_cost)
                })
            else:
                # No price available for this ingredient
                breakdown.append({
                    'ingredient_id': item.ingredient_id,
                    'ingredient_name': item.ingredient.name,
                    'quantity': float(item.quantity),
                    'unit': item.unit.value,
                    'unit_cost': None,
                    'item_cost': None
                })
        
        return {
            'product_id': product.id,
            'product_name': product.name,
            'mode': mode,
            'breakdown': breakdown,
            'total_cost': float(total_cost) if total_cost else None
        }
    
    @staticmethod
    def calculate_all_costs(db: Session, mode: str = "current"):
        """Calculate costs for all active products with grand total"""
        
        products = ProductService.get_all(db, include_inactive=False)
        
        product_costs = []
        grand_total = Decimal('0')
        
        for product in products:
            cost_data = CostCalculationService.calculate_product_cost(db, product.id, mode)
            product_costs.append({
                'product_id': product.id,
                'product_name': product.name,
                'total_cost': cost_data['total_cost']
            })
            
            if cost_data['total_cost'] is not None:
                grand_total += Decimal(str(cost_data['total_cost']))
        
        return {
            'mode': mode,
            'products': product_costs,
            'grand_total': float(grand_total)
        }
