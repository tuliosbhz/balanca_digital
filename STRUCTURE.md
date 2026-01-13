# Project Structure

## Directory Layout

```
restaurant-cost-calculator/
│
├── backend/                      # FastAPI backend
│   ├── __init__.py
│   ├── main.py                   # FastAPI app & endpoints
│   ├── database.py               # SQLAlchemy setup & session management
│   ├── models.py                 # Database models (ORM)
│   ├── services.py               # Business logic layer
│   └── seed_data.py              # Sample data population script
│
├── ui/                           # Streamlit frontend
│   ├── __init__.py
│   ├── app.py                    # Main page (home)
│   ├── utils.py                  # API client functions
│   └── pages/                    # Streamlit multi-page app
│       ├── 1_Ingredients.py      # Ingredient management
│       ├── 2_Products.py         # Product management
│       ├── 3_Recipe_Editor.py    # Recipe editing
│       └── 4_Summary.py          # Cost summary & reports
│
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── .env.example                  # Environment variables template
│
├── run_local.bat                 # Windows launcher script
├── setup.bat                     # One-time setup script
│
├── README.md                     # Main documentation
├── QUICKSTART.md                 # Quick start guide
├── BUILD.md                      # Build & packaging instructions
├── STRUCTURE.md                  # This file
│
└── test_setup.py                 # Setup verification script
```

## File Descriptions

### Backend Files

#### `backend/main.py`
- FastAPI application entry point
- All API endpoints (RESTful)
- Request/response models (Pydantic)
- CORS middleware configuration
- API documentation via Swagger/ReDoc

**Key Endpoints:**
- `GET /ingredients` - List all ingredients
- `POST /ingredients` - Create ingredient
- `PUT /ingredients/{id}` - Update ingredient
- `POST /ingredients/{id}/prices` - Add price
- `GET /products` - List products with costs
- `POST /products` - Create product
- `PUT /products/{id}/recipe` - Update recipe
- `GET /products/{id}/cost` - Get cost breakdown
- `GET /costs/summary` - Get summary with grand total

#### `backend/database.py`
- SQLAlchemy engine configuration
- Session factory
- Database initialization
- Dependency injection for DB sessions

#### `backend/models.py`
- ORM models matching database schema
- Relationships between tables
- Constraints and validations
- Enums for units and price types

**Models:**
- `Ingredient` - Ingredient master data
- `IngredientPrice` - Price history per ingredient
- `Product` - Product master data
- `RecipeItem` - Many-to-many link with quantities

#### `backend/services.py`
- Business logic layer
- Separates concerns from API layer
- Handles complex operations

**Services:**
- `IngredientService` - CRUD for ingredients
- `IngredientPriceService` - Price management & activation
- `ProductService` - CRUD for products
- `RecipeService` - Recipe CRUD
- `CostCalculationService` - Cost calculations & breakdowns

#### `backend/seed_data.py`
- Populates database with sample data
- Useful for testing and demos
- Creates realistic examples

### Frontend Files

#### `ui/app.py`
- Home page of Streamlit app
- API connection check
- Quick stats dashboard
- Navigation instructions

#### `ui/utils.py`
- API client functions
- HTTP requests to backend
- Error handling
- Centralized API communication

#### `ui/pages/1_Ingredients.py`
- Ingredient list view
- Add new ingredients form
- Price management (current/reference)
- Price history display

#### `ui/pages/2_Products.py`
- Product list with calculated costs
- Mode selector (current/reference)
- Add new products
- View product details and recipes

#### `ui/pages/3_Recipe_Editor.py`
- Select product to edit
- Add/remove ingredients
- Live cost calculation
- Recipe validation
- Save/reset functionality

#### `ui/pages/4_Summary.py`
- All products cost summary
- Grand total display
- Cost comparison (current vs reference)
- Charts and visualizations
- CSV export

### Configuration Files

#### `requirements.txt`
Python dependencies:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sqlalchemy` - ORM
- `streamlit` - UI framework
- `requests` - HTTP client
- `python-dotenv` - Environment variables
- `pyinstaller` - Executable builder

#### `.gitignore`
Excludes from version control:
- Python cache files
- Virtual environment
- Database files
- IDE settings
- Build artifacts

#### `.env.example`
Template for environment variables (optional)

### Scripts

#### `run_local.bat`
- Starts backend and frontend
- Opens separate command windows
- Waits for backend to initialize
- Suitable for development and production

#### `setup.bat`
- One-time setup script
- Creates virtual environment
- Installs dependencies
- Seeds sample data
- Verifies installation

#### `test_setup.py`
- Verifies installation
- Tests imports
- Checks database
- Validates API configuration
- Tests services

### Documentation

#### `README.md`
- Full project documentation
- Installation instructions
- Usage guide
- API documentation
- Troubleshooting

#### `QUICKSTART.md`
- Simplified getting started guide
- Step-by-step instructions
- Common issues and solutions
- Tips for first-time users

#### `BUILD.md`
- Packaging instructions
- PyInstaller configuration
- Distribution strategies
- Docker option

## Data Flow

```
User Interface (Streamlit)
         ↓
    ui/utils.py (HTTP requests)
         ↓
    backend/main.py (FastAPI endpoints)
         ↓
    backend/services.py (Business logic)
         ↓
    backend/models.py (ORM)
         ↓
    Database (SQLite)
```

## Database Schema

### Tables

1. **ingredients**
   - id (PK)
   - name (unique)
   - base_unit (enum: g, ml, unit)
   - is_active
   - created_at, updated_at

2. **ingredient_prices**
   - id (PK)
   - ingredient_id (FK → ingredients)
   - supplier_name
   - pack_price, pack_quantity, pack_unit
   - unit_cost (calculated)
   - price_type (enum: current, reference)
   - effective_from
   - is_active

3. **products**
   - id (PK)
   - name (unique)
   - is_active
   - created_at, updated_at

4. **recipe_items**
   - id (PK)
   - product_id (FK → products)
   - ingredient_id (FK → ingredients)
   - quantity
   - unit (must match ingredient base_unit)
   - Constraint: unique(product_id, ingredient_id)

## Key Features

### Cost Calculation Logic

1. Get active price for ingredient + price_type
2. Calculate: item_cost = quantity × unit_cost
3. Sum all items in recipe = product_cost
4. Sum all products = grand_total

### Price Management

- Only one active price per (ingredient, price_type)
- Adding new price automatically deactivates previous
- Maintains history for audit

### Validation

- Unit consistency (recipe unit = ingredient base unit)
- Positive quantities and prices
- Unique names for ingredients and products
- No duplicate ingredients in recipe

## Extension Points

To add features:

1. **New API endpoint**: Add to `backend/main.py`
2. **New business logic**: Add to `backend/services.py`
3. **New UI page**: Add to `ui/pages/`
4. **New model**: Add to `backend/models.py`

## Development Workflow

1. Start backend: `python -m uvicorn backend.main:app --reload`
2. Start frontend: `streamlit run ui/app.py`
3. Make changes (auto-reload enabled)
4. Test via UI or API docs at http://127.0.0.1:8000/docs

## Production Deployment

Options:
1. **Windows EXE**: Use PyInstaller (see BUILD.md)
2. **Folder distribution**: ZIP entire project
3. **Docker**: Container deployment
4. **Cloud**: Deploy to Heroku, AWS, Azure

## Testing

Run verification:
```bash
python test_setup.py
```

Manual testing:
1. Add ingredient
2. Set prices
3. Create product
4. Build recipe
5. View summary

## Security Notes

- SQLite file-based (local only)
- No authentication (single-user)
- CORS open (for local development)
- Not production-hardened
- Suitable for desktop use only

## Performance

- SQLite: Fast for small datasets (<10k records)
- No caching implemented
- Suitable for single user
- Recipe calculations are on-demand

## Limitations (MVP)

- Single user only
- No user authentication
- No data backup automation
- No network/multi-device support
- Basic error handling
- No data export to formats other than CSV

## Future Enhancements (Not in MVP)

- Multi-user support
- Authentication/authorization
- Cloud database
- Advanced reporting
- Price forecasting
- Supplier management
- Purchase order generation
- Inventory tracking
- Recipe versioning
- Batch operations
