# 🔧 Troubleshooting Guide

## Common Issues and Solutions

---

### Issue: "Python is not recognized"

**Symptoms:**
- Error when running `python --version`
- Setup.bat fails immediately

**Solution:**
1. Install Python from https://python.org/downloads/
2. During installation, CHECK "Add Python to PATH"
3. Restart Command Prompt
4. Verify: `python --version`

---

### Issue: "Cannot connect to backend API"

**Symptoms:**
- Red error message in Streamlit UI
- "⚠️ Cannot connect to backend API"

**Solution 1: Backend not running**
```bash
# Check if backend is running
# Open Command Prompt and run:
netstat -ano | findstr :8000

# If nothing shows, start backend manually:
venv\Scripts\activate
python -m uvicorn backend.main:app
```

**Solution 2: Port already in use**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual number)
taskkill /PID <PID> /F

# Restart backend
python -m uvicorn backend.main:app
```

**Solution 3: Firewall blocking**
- Windows Defender may block local connections
- Allow Python through firewall when prompted
- Or temporarily disable firewall for testing

---

### Issue: "Port 8501 already in use"

**Symptoms:**
- Streamlit won't start
- Error: "Address already in use"

**Solution:**
```bash
# Find process using port 8501
netstat -ano | findstr :8501

# Kill the process
taskkill /PID <PID> /F

# Restart Streamlit
streamlit run ui/app.py
```

---

### Issue: "Module not found"

**Symptoms:**
- `ModuleNotFoundError: No module named 'fastapi'`
- `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt

# If still failing, recreate venv
rmdir /s venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

### Issue: "Database is locked"

**Symptoms:**
- Error: "database is locked"
- Operations fail randomly

**Solution 1: Close all instances**
1. Close all backend windows
2. Close all Streamlit windows
3. Wait 10 seconds
4. Restart application

**Solution 2: Delete and recreate database**
```bash
# Warning: This deletes all data!
del restaurant_costs.db
python backend/seed_data.py
```

**Solution 3: Check file permissions**
- Ensure `restaurant_costs.db` is not read-only
- Check antivirus isn't locking the file

---

### Issue: "No ingredients/products showing"

**Symptoms:**
- Empty lists in UI
- "No ingredients yet" message

**Solution:**
```bash
# Populate with sample data
venv\Scripts\activate
python backend/seed_data.py

# Or add manually through UI
```

---

### Issue: "Recipe unit doesn't match"

**Symptoms:**
- Error: "Unit 'ml' does not match ingredient base unit 'g'"
- Can't save recipe

**Solution:**
- Check ingredient base unit on Ingredients page
- Recipe must use the same unit
- Example: If flour is "g", recipe must use "g" not "ml"

**Fix:**
1. Go to Ingredients page
2. Check base unit for ingredient
3. Go to Recipe Editor
4. Use matching unit

---

### Issue: "Cost showing as N/A"

**Symptoms:**
- Product cost shows "N/A"
- Breakdown shows "No price set"

**Solution:**
1. Go to Ingredients page
2. Select the ingredient
3. Set current price (if viewing current mode)
4. Set reference price (if viewing reference mode)
5. Return to Products or Summary page

---

### Issue: "Virtual environment not activating"

**Symptoms:**
- `venv\Scripts\activate` does nothing
- Prompt doesn't show (venv)

**Solution 1: Execution Policy (PowerShell)**
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again
venv\Scripts\Activate.ps1
```

**Solution 2: Use Command Prompt instead**
```bash
# Use cmd.exe instead of PowerShell
venv\Scripts\activate.bat
```

---

### Issue: "Streamlit not opening in browser"

**Symptoms:**
- Streamlit starts but browser doesn't open
- Terminal shows "You can now view your Streamlit app in your browser"

**Solution:**
1. Manually open browser
2. Navigate to: http://localhost:8501
3. If that doesn't work, try: http://127.0.0.1:8501

---

### Issue: "API returns 422 Unprocessable Entity"

**Symptoms:**
- Error in UI when submitting forms
- 422 error in backend logs

**Causes:**
- Invalid data format
- Missing required fields
- Negative values where positive required

**Solution:**
1. Check form inputs are filled
2. Ensure quantities are positive
3. Verify units are selected
4. Check for duplicate names

---

### Issue: "Setup.bat fails at pip install"

**Symptoms:**
- Error during `pip install -r requirements.txt`
- SSL errors or timeout errors

**Solution 1: Update pip**
```bash
python -m pip install --upgrade pip
```

**Solution 2: Use different index**
```bash
pip install -r requirements.txt --index-url https://pypi.org/simple
```

**Solution 3: Install packages individually**
```bash
pip install fastapi
pip install uvicorn
pip install sqlalchemy
pip install streamlit
pip install requests
```

---

### Issue: "Test setup fails"

**Symptoms:**
- `python test_setup.py` shows failures

**Solution:**
```bash
# Check what failed
python test_setup.py

# If imports fail:
pip install -r requirements.txt

# If database fails:
del restaurant_costs.db
python backend/seed_data.py

# If API fails:
# Check backend/main.py exists and has no syntax errors
```

---

### Issue: "Decimal/float precision errors"

**Symptoms:**
- Costs show many decimal places
- Calculations slightly off

**Note:** This is expected behavior!
- The app uses Decimal for precision
- Displays show 2-4 decimal places
- Small differences (0.0001) are normal for unit costs

---

### Issue: "Can't delete ingredient/product"

**Symptoms:**
- Want to remove item completely
- No delete button visible

**Note:** MVP doesn't include deletion!
- Use "is_active" toggle instead
- Inactive items hidden from lists
- Preserves data integrity

**Workaround:**
```bash
# To completely remove data:
del restaurant_costs.db
python backend/seed_data.py
```

---

### Issue: "Application slow or unresponsive"

**Symptoms:**
- UI takes long to load
- Calculations slow

**Solutions:**
1. **Too much data:**
   - SQLite is fast for <10k records
   - Beyond that, performance may degrade

2. **Backend not responding:**
   - Check backend terminal for errors
   - Restart backend

3. **Browser issues:**
   - Clear browser cache
   - Try different browser
   - Close other tabs

---

### Issue: "Changes not saving"

**Symptoms:**
- Click save but changes revert
- Data doesn't persist

**Solutions:**
1. **Recipe Editor:** Click "💾 Save Recipe" button
2. **Ingredients/Products:** Forms auto-save on submit
3. **Check for error messages** in UI
4. **Backend errors:** Check backend terminal

---

### Issue: "Numbers showing with many decimals"

**Symptoms:**
- Costs like 1.2345678
- Want cleaner display

**Solution:**
This is cosmetic - calculations are correct
- Unit costs: 4 decimal places (normal)
- Pack prices: 2 decimal places
- Total costs: 2 decimal places

---

## Getting Help

### Diagnostic Steps

1. **Check Python installation:**
   ```bash
   python --version
   ```

2. **Check dependencies:**
   ```bash
   venv\Scripts\activate
   pip list
   ```

3. **Run test script:**
   ```bash
   python test_setup.py
   ```

4. **Check ports:**
   ```bash
   netstat -ano | findstr :8000
   netstat -ano | findstr :8501
   ```

5. **Check API directly:**
   - Open browser: http://127.0.0.1:8000/docs
   - Should see Swagger UI

### Log Files

**Backend logs:**
- Check terminal running uvicorn
- Look for error stack traces

**Frontend logs:**
- Check terminal running streamlit
- Look for connection errors

### Clean Reinstall

If all else fails:
```bash
# 1. Backup database (if you have data)
copy restaurant_costs.db restaurant_costs.db.backup

# 2. Delete everything
rmdir /s venv
del restaurant_costs.db

# 3. Reinstall
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 4. Restore data or create new
python backend/seed_data.py
```

---

## Still Having Issues?

1. Check README.md for detailed documentation
2. Review STRUCTURE.md to understand architecture
3. Check API docs at http://127.0.0.1:8000/docs
4. Ensure you're using Python 3.10 or higher
5. Try on a different Windows machine

---

**Most issues are solved by:**
- ✅ Activating virtual environment
- ✅ Reinstalling dependencies
- ✅ Restarting backend/frontend
- ✅ Checking port availability
- ✅ Setting prices before viewing costs
