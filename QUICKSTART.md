# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Python (if not already installed)
1. Go to https://python.org/downloads/
2. Download Python 3.10 or higher
3. Run installer and **check "Add Python to PATH"**
4. Verify: Open Command Prompt and type `python --version`

### Step 2: Setup the Application
1. Extract the project folder to any location
2. Double-click `setup.bat`
3. Wait for installation to complete (may take a few minutes)

### Step 3: Run the Application
1. Double-click `run_local.bat`
2. Two windows will open:
   - Backend server (don't close this)
   - Frontend UI (browser will open automatically)
3. Start using the app!

---

## 📖 Using the Application

### First Time Setup

1. **Add Ingredients** (Page 1)
   - Click "Add New Ingredient" tab
   - Enter: Flour, 1000g base unit
   - Set current price: $5.99 for 1000g
   - Repeat for other ingredients

2. **Create Products** (Page 2)
   - Click "Add New Product" tab
   - Enter: Chocolate Cake
   - Repeat for other products

3. **Build Recipes** (Page 3)
   - Select "Chocolate Cake"
   - Add ingredients: 300g Flour, 200g Sugar, etc.
   - Click "Save Recipe"

4. **View Summary** (Page 4)
   - See all product costs
   - View grand total
   - Compare current vs reference prices

### Using Sample Data

Want to skip setup? Run this in Command Prompt:
```
venv\Scripts\activate
python backend/seed_data.py
```

This will create sample ingredients, prices, and products.

---

## 🔧 Troubleshooting

### "Cannot connect to backend API"
- Make sure backend is running (run_local.bat should start it)
- Check if port 8000 is free
- Try manually: `venv\Scripts\activate && python -m uvicorn backend.main:app`

### "Port already in use"
- Close other applications using ports 8000 or 8501
- Find process: `netstat -ano | findstr :8000`
- Kill process: `taskkill /PID <number> /F`

### "Module not found"
- Run setup.bat again
- Manually: `venv\Scripts\activate && pip install -r requirements.txt`

### Database is locked
- Close all running instances
- Delete `restaurant_costs.db`
- Restart application

---

## 💡 Tips

- **Current vs Reference Prices**: Use "reference" for baseline costs, "current" for actual market prices
- **Units Must Match**: Recipe units must match ingredient base units
- **Active vs Inactive**: Deactivate products/ingredients to exclude from calculations
- **Export Data**: Use Summary page to download CSV reports

---

## 📞 Need Help?

1. Check README.md for detailed documentation
2. Run test script: `python test_setup.py`
3. Check API docs: http://127.0.0.1:8000/docs (when backend is running)

---

## 🎯 Next Steps

- [ ] Add all your ingredients
- [ ] Set current and reference prices
- [ ] Create your products
- [ ] Build recipes
- [ ] Review cost summary
- [ ] Export reports

Enjoy calculating your costs! 🍽️
