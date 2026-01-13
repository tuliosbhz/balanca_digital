from sqlalchemy import Column, Integer, String, Boolean, DateTime, Numeric, ForeignKey, Enum as SQLEnum, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from backend.database import Base


class UnitEnum(enum.Enum):
    """Unit types for ingredients and measurements"""
    g = "g"
    ml = "ml"
    unit = "unit"


class PriceTypeEnum(enum.Enum):
    """Price type for ingredient prices"""
    current = "current"
    reference = "reference"


class Ingredient(Base):
    __tablename__ = "ingredients"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    base_unit = Column(SQLEnum(UnitEnum), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    prices = relationship("IngredientPrice", back_populates="ingredient", cascade="all, delete-orphan")
    recipe_items = relationship("RecipeItem", back_populates="ingredient")


class IngredientPrice(Base):
    __tablename__ = "ingredient_prices"
    
    id = Column(Integer, primary_key=True, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False, index=True)
    supplier_name = Column(String, nullable=True)
    pack_price = Column(Numeric(10, 2), nullable=False)
    pack_quantity = Column(Numeric(10, 3), nullable=False)
    pack_unit = Column(SQLEnum(UnitEnum), nullable=False)
    unit_cost = Column(Numeric(10, 4), nullable=False)  # Calculated: pack_price / pack_quantity
    price_type = Column(SQLEnum(PriceTypeEnum), nullable=False, index=True)
    effective_from = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    # Relationships
    ingredient = relationship("Ingredient", back_populates="prices")
    
    # Constraints
    __table_args__ = (
        CheckConstraint('pack_price >= 0', name='check_pack_price_positive'),
        CheckConstraint('pack_quantity > 0', name='check_pack_quantity_positive'),
        CheckConstraint('unit_cost >= 0', name='check_unit_cost_positive'),
    )


class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    recipe_items = relationship("RecipeItem", back_populates="product", cascade="all, delete-orphan")


class RecipeItem(Base):
    __tablename__ = "recipe_items"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False, index=True)
    quantity = Column(Numeric(10, 3), nullable=False)
    unit = Column(SQLEnum(UnitEnum), nullable=False)
    
    # Relationships
    product = relationship("Product", back_populates="recipe_items")
    ingredient = relationship("Ingredient", back_populates="recipe_items")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('product_id', 'ingredient_id', name='unique_product_ingredient'),
        CheckConstraint('quantity > 0', name='check_quantity_positive'),
    )
