# Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                      (Streamlit Frontend)                       │
├─────────────────────────────────────────────────────────────────┤
│  🏠 Home         │  🥕 Ingredients  │  📦 Products  │  📝 Recipe │
│  app.py          │  Page 1          │  Page 2       │  Page 3    │
│  - Quick Stats   │  - List view     │  - List view  │  - Editor  │
│  - Navigation    │  - Add/Edit      │  - Add/Edit   │  - Add/Del │
│                  │  - Set Prices    │  - View cost  │  - Preview │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP Requests (utils.py)
                              │
┌─────────────────────────────▼─────────────────────────────────────┐
│                          API LAYER                                │
│                   (FastAPI Backend - main.py)                     │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Endpoints:                                                       │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ GET  /ingredients                                           │ │
│  │ POST /ingredients                                           │ │
│  │ PUT  /ingredients/{id}                                      │ │
│  │ GET  /ingredients/{id}/prices                               │ │
│  │ POST /ingredients/{id}/prices                               │ │
│  ├─────────────────────────────────────────────────────────────┤ │
│  │ GET  /products                                              │ │
│  │ POST /products                                              │ │
│  │ PUT  /products/{id}                                         │ │
│  │ GET  /products/{id}/recipe                                  │ │
│  │ PUT  /products/{id}/recipe                                  │ │
│  │ GET  /products/{id}/cost                                    │ │
│  ├─────────────────────────────────────────────────────────────┤ │
│  │ GET  /costs/summary                                         │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                │ Depends on
                                │
┌───────────────────────────────▼───────────────────────────────────┐
│                        BUSINESS LOGIC                             │
│                     (services.py - Services)                      │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌───────────────────────┐  ┌──────────────────────────┐         │
│  │  IngredientService    │  │  ProductService          │         │
│  │  - get_all()          │  │  - get_all()             │         │
│  │  - get_by_id()        │  │  - get_by_id()           │         │
│  │  - create()           │  │  - create()              │         │
│  │  - update()           │  │  - update()              │         │
│  └───────────────────────┘  └──────────────────────────┘         │
│                                                                   │
│  ┌───────────────────────┐  ┌──────────────────────────┐         │
│  │ IngredientPriceServ.  │  │  RecipeService           │         │
│  │  - get_prices()       │  │  - get_recipe()          │         │
│  │  - get_active_price() │  │  - replace_recipe()      │         │
│  │  - create_price()     │  │                          │         │
│  └───────────────────────┘  └──────────────────────────┘         │
│                                                                   │
│  ┌─────────────────────────────────────────────────────┐         │
│  │  CostCalculationService                             │         │
│  │  - calculate_product_cost()                         │         │
│  │  - calculate_all_costs()                            │         │
│  └─────────────────────────────────────────────────────┘         │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                │ Uses ORM
                                │
┌───────────────────────────────▼───────────────────────────────────┐
│                          DATA LAYER                               │
│                  (SQLAlchemy ORM - models.py)                     │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────┐  ┌─────────────────┐                        │
│  │  Ingredient     │  │  Product        │                        │
│  ├─────────────────┤  ├─────────────────┤                        │
│  │ id              │  │ id              │                        │
│  │ name            │  │ name            │                        │
│  │ base_unit       │  │ is_active       │                        │
│  │ is_active       │  │ created_at      │                        │
│  │ created_at      │  │ updated_at      │                        │
│  │ updated_at      │  └─────────────────┘                        │
│  └─────────────────┘                                             │
│                                                                   │
│  ┌──────────────────────────┐  ┌─────────────────┐               │
│  │  IngredientPrice         │  │  RecipeItem     │               │
│  ├──────────────────────────┤  ├─────────────────┤               │
│  │ id                       │  │ id              │               │
│  │ ingredient_id (FK)       │  │ product_id (FK) │               │
│  │ supplier_name            │  │ ingredient_id   │               │
│  │ pack_price               │  │ quantity        │               │
│  │ pack_quantity            │  │ unit            │               │
│  │ pack_unit                │  └─────────────────┘               │
│  │ unit_cost                │                                    │
│  │ price_type               │                                    │
│  │ effective_from           │                                    │
│  │ is_active                │                                    │
│  └──────────────────────────┘                                    │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                │ Persists to
                                │
┌───────────────────────────────▼───────────────────────────────────┐
│                         DATABASE                                  │
│                  (SQLite - restaurant_costs.db)                   │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  File-based relational database                                  │
│  - ACID compliant                                                │
│  - No server required                                            │
│  - Single file storage                                           │
│  - Fast for small datasets                                       │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

## Data Flow Example: "Get Product Cost"

```
User Action: Click "Summary" page → Select "Chocolate Cake"
     │
     ▼
┌────────────────────────────────────────────────────┐
│ 1. UI (Summary.py)                                 │
│    - api.get_product_cost(product_id, "current")  │
└────────────────┬───────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────┐
│ 2. API Client (utils.py)                          │
│    - HTTP GET /products/1/cost?mode=current       │
└────────────────┬───────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────┐
│ 3. API Endpoint (main.py)                         │
│    - get_product_cost(product_id=1, mode="current")│
└────────────────┬───────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────┐
│ 4. Service (services.py)                          │
│    CostCalculationService.calculate_product_cost()│
│    - Get product from DB                          │
│    - Get recipe items                             │
│    - For each ingredient:                         │
│      * Get active price (current)                 │
│      * Calculate: quantity × unit_cost            │
│    - Sum all item costs                           │
└────────────────┬───────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────┐
│ 5. ORM (models.py)                                │
│    - Query Product by id                          │
│    - Query RecipeItem where product_id = 1        │
│    - Query IngredientPrice where:                 │
│      * ingredient_id IN (recipe ingredients)      │
│      * price_type = "current"                     │
│      * is_active = true                           │
└────────────────┬───────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────┐
│ 6. Database (SQLite)                              │
│    - Execute SQL queries                          │
│    - Return rows                                  │
└────────────────┬───────────────────────────────────┘
                 │
                 ▼ (Return path)
┌────────────────────────────────────────────────────┐
│ 7. Response bubbles back up                       │
│    {                                              │
│      "product_name": "Chocolate Cake",            │
│      "breakdown": [                               │
│        {                                          │
│          "ingredient": "Flour",                   │
│          "quantity": 300,                         │
│          "unit_cost": 0.00599,                    │
│          "item_cost": 1.797                       │
│        },                                         │
│        ...                                        │
│      ],                                           │
│      "total_cost": 8.47                           │
│    }                                              │
└────────────────┬───────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────┐
│ 8. UI displays formatted result                   │
│    - Show breakdown table                         │
│    - Show total: $8.47                            │
└────────────────────────────────────────────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────────────────┐
│                   FRONTEND                          │
├─────────────────────────────────────────────────────┤
│  Streamlit 1.30.0                                   │
│  - Multi-page app structure                         │
│  - Forms, tables, charts                            │
│  - Session state management                         │
│                                                     │
│  Requests 2.31.0                                    │
│  - HTTP client for API calls                        │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                   BACKEND                           │
├─────────────────────────────────────────────────────┤
│  FastAPI 0.109.0                                    │
│  - RESTful API framework                            │
│  - Automatic validation (Pydantic)                  │
│  - Auto-generated docs                              │
│                                                     │
│  Uvicorn 0.27.0                                     │
│  - ASGI server                                      │
│  - Hot reload support                               │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                   DATABASE                          │
├─────────────────────────────────────────────────────┤
│  SQLAlchemy 2.0.25                                  │
│  - ORM mapper                                       │
│  - Relationship management                          │
│  - Migration support                                │
│                                                     │
│  SQLite (built-in)                                  │
│  - File-based database                              │
│  - No server required                               │
│  - ACID compliant                                   │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                   PACKAGING                         │
├─────────────────────────────────────────────────────┤
│  PyInstaller 6.3.0                                  │
│  - Windows executable generation                    │
│  - Dependency bundling                              │
└─────────────────────────────────────────────────────┘
```

## Deployment Modes

### Development Mode
```
Terminal 1:                    Terminal 2:
┌────────────────────┐        ┌────────────────────┐
│ Backend            │        │ Frontend           │
│ uvicorn --reload   │◄─────┐ │ streamlit run      │
│ Port: 8000         │      └─┤ Port: 8501         │
│ Auto-reload: ON    │        │ Auto-reload: ON    │
└────────────────────┘        └────────────────────┘
```

### Production Mode (run_local.bat)
```
┌──────────────────────────────────────────────┐
│ run_local.bat                                │
├──────────────────────────────────────────────┤
│                                              │
│  Starts ─┬─► Backend (Port 8000)             │
│          │                                   │
│          └─► Frontend (Port 8501)            │
│                                              │
│  Opens browser automatically                 │
└──────────────────────────────────────────────┘
```

### Packaged Mode (PyInstaller)
```
┌──────────────────────────────────────────────┐
│ RestaurantCostCalculator.exe                 │
├──────────────────────────────────────────────┤
│                                              │
│  Single executable bundle containing:        │
│  - Python runtime                            │
│  - All dependencies                          │
│  - Backend + Frontend                        │
│  - Database (created on first run)           │
│                                              │
└──────────────────────────────────────────────┘
```

## Security Model

```
┌─────────────────────────────────────────────────┐
│  No Authentication Required                     │
│  (Single-user desktop application)              │
├─────────────────────────────────────────────────┤
│                                                 │
│  ✓ Local-only access (127.0.0.1)               │
│  ✓ No external network exposure                 │
│  ✓ File-based database (local file system)     │
│  ✓ CORS enabled for localhost only             │
│  ✗ No user authentication                       │
│  ✗ No authorization                             │
│  ✗ No encryption at rest                        │
│                                                 │
│  Suitable for: Single user on local machine    │
│  NOT suitable for: Multi-user or web deployment│
│                                                 │
└─────────────────────────────────────────────────┘
```

## Performance Characteristics

```
┌─────────────────────────────────────────────────┐
│  SQLite Performance                             │
├─────────────────────────────────────────────────┤
│  Good:     < 10,000 records                     │
│  Acceptable: 10,000 - 100,000 records           │
│  Slow:     > 100,000 records                    │
├─────────────────────────────────────────────────┤
│  Expected dataset for MVP:                      │
│  - Ingredients: < 100                           │
│  - Products: < 100                              │
│  - Recipe items: < 500                          │
│  - Prices: < 1,000 (with history)              │
│                                                 │
│  = Excellent performance expected               │
└─────────────────────────────────────────────────┘
```
