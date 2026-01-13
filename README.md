# Restaurant Cost Calculator MVP

A simple desktop application to calculate product costs based on ingredient prices.

## Features

- Manage ingredients with current and reference prices
- Define products with recipes (ingredient quantities)
- Automatically calculate product costs
- View cost breakdowns and summaries
- Compare current vs reference pricing

## Requirements

- Windows 10/11
- Python 3.10 or higher

## Quick Start (Development)

### 1. Install Python

Download and install Python from [python.org](https://www.python.org/downloads/)

Make sure to check "Add Python to PATH" during installation.

### 2. Setup

Open Command Prompt or PowerShell in the project folder and run:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the Application

Double-click `run_local.bat` or run in Command Prompt:

```bash
run_local.bat
```

This will:
- Start the backend API on http://127.0.0.1:8000
- Start the frontend UI on http://localhost:8501
- Open your browser automatically

### 4. Manual Start (Alternative)

If you prefer to start services separately:

**Terminal 1 - Backend:**
```bash
venv\Scripts\activate
python -m uvicorn backend.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
venv\Scripts\activate
streamlit run ui/app.py
```

## Usage Guide

### Page 1: Ingredients
1. Add ingredients with their base unit (g, ml, or unit)
2. Set current price: enter pack price, quantity, and unit
3. Set reference price: for comparison purposes

### Page 2: Products
1. View all products with calculated costs
2. Add new products
3. Switch between "Current" and "Reference" price modes

### Page 3: Recipe Editor
1. Select a product to edit
2. Add ingredients and specify quantities
3. View live cost breakdown

### Page 4: Summary
- See all product costs at a glance
- View grand total for all products
- Export or review cost data

## Database

The application uses SQLite with a local file `restaurant_costs.db` in the project root.

Database is automatically created on first run.

## Building Executable (Optional)

To create a standalone Windows executable:

### Option 1: PyInstaller (UI Only)

```bash
venv\Scripts\activate
pyinstaller --onefile --windowed --add-data "ui;ui" --name RestaurantCostCalc ui/app.py
```

Note: You'll need to manually start the backend or bundle it separately.

### Option 2: Package as Folder

Create a distributable folder with all files:

1. Copy the entire project folder
2. Include Python installer or instructions
3. Include `run_local.bat` for easy startup

### Recommended Distribution

For simplest distribution to non-technical users:

1. Create a ZIP file with:
   - Project folder
   - `run_local.bat`
   - `INSTALL.txt` with Python installation instructions
   - `requirements.txt`

2. User steps:
   - Install Python 3.10+
   - Unzip folder
   - Double-click `setup.bat` (if provided)
   - Double-click `run_local.bat`

## Project Structure

```
restaurant-cost-calculator/
├── backend/
│   ├── __init__.py
│   ├── main.py           # FastAPI app entry point
│   ├── database.py       # Database connection
│   ├── models.py         # SQLAlchemy models
│   └── services.py       # Business logic
├── ui/
│   ├── app.py            # Streamlit main app
│   ├── pages/
│   │   ├── 1_Ingredients.py
│   │   ├── 2_Products.py
│   │   ├── 3_Recipe_Editor.py
│   │   └── 4_Summary.py
│   └── utils.py          # Helper functions
├── requirements.txt
├── run_local.bat
├── .gitignore
└── README.md
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Troubleshooting

### Port Already in Use

If port 8000 or 8501 is already in use:

```bash
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

### Database Locked

Close all running instances of the app and restart.

### Module Not Found

Ensure virtual environment is activated and dependencies are installed:

```bash
venv\Scripts\activate
pip install -r requirements.txt
```

## Development

### Adding Sample Data

A seed script is included to populate sample data:

```bash
python backend/seed_data.py
```

### Resetting Database

Delete `restaurant_costs.db` and restart the application.

## License

MIT License - Free for personal and commercial use.

## Support

For issues or questions, please create an issue in the repository.
