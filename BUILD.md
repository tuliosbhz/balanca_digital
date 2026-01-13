# Restaurant Cost Calculator - Build Instructions

## Building a Windows Executable

This guide explains how to package the application into a standalone Windows executable.

### Prerequisites

1. Python 3.10+ installed
2. All dependencies installed: `pip install -r requirements.txt`

### Option 1: PyInstaller (Recommended for Distribution)

PyInstaller can bundle Python applications into standalone executables.

#### Building the Streamlit UI

```bash
# Activate virtual environment
venv\Scripts\activate

# Build the Streamlit UI
pyinstaller --onefile --windowed ^
    --name "RestaurantCostCalculator" ^
    --icon=icon.ico ^
    --add-data "ui;ui" ^
    --hidden-import streamlit ^
    --hidden-import requests ^
    ui/app.py

# The executable will be in dist/RestaurantCostCalculator.exe
```

#### Building the FastAPI Backend

```bash
# Build the backend
pyinstaller --onefile ^
    --name "RestaurantCostBackend" ^
    --hidden-import uvicorn ^
    --hidden-import fastapi ^
    --hidden-import sqlalchemy ^
    backend/main.py

# The executable will be in dist/RestaurantCostBackend.exe
```

#### Creating a Combined Launcher

Create a file `launcher.bat`:

```batch
@echo off
start "Backend" RestaurantCostBackend.exe
timeout /t 3 /nobreak > nul
start "Frontend" RestaurantCostCalculator.exe
```

### Option 2: Folder Distribution (Easier)

Instead of creating a single executable, distribute the entire project folder:

1. Create a ZIP file with:
   - Project folder (excluding venv/)
   - requirements.txt
   - setup.bat
   - run_local.bat
   - README.md

2. User instructions:
   - Extract ZIP
   - Double-click setup.bat (one-time)
   - Double-click run_local.bat (to run)

### Option 3: Docker (Advanced)

For a completely portable solution, use Docker:

```dockerfile
# Dockerfile (create this file)
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000 8501

CMD ["sh", "-c", "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 & streamlit run ui/app.py --server.port 8501 --server.address 0.0.0.0"]
```

Build and run:
```bash
docker build -t restaurant-cost-calc .
docker run -p 8000:8000 -p 8501:8501 restaurant-cost-calc
```

### Troubleshooting

#### PyInstaller Issues

1. **Import errors**: Add missing modules with `--hidden-import`
2. **Large file size**: Use `--exclude-module` to remove unused packages
3. **Slow startup**: This is normal for PyInstaller executables

#### Recommended: Portable Python Distribution

For easiest distribution to non-technical users:

1. Download WinPython or Python Embedded
2. Copy your project to the Python distribution folder
3. Create a simple launcher script
4. ZIP everything together

### Distribution Checklist

- [ ] Test on a clean Windows machine
- [ ] Include README with clear instructions
- [ ] Include sample data or seed script
- [ ] Test both setup.bat and run_local.bat
- [ ] Verify database is created correctly
- [ ] Check that ports 8000 and 8501 are available

### Best Practice for End Users

For the simplest user experience, we recommend **Option 2** (Folder Distribution):

1. User downloads ZIP file
2. Extract to any folder
3. Run setup.bat once
4. Run run_local.bat to use the app

This avoids PyInstaller complexity and makes updates easier.
