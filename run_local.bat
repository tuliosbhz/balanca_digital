@echo off
echo Starting Restaurant Cost Calculator...
echo.
echo Starting Backend (FastAPI)...
start "Backend Server" cmd /k "python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
timeout /t 3 /nobreak > nul
echo.
echo Starting Frontend (Streamlit)...
start "Frontend UI" cmd /k "streamlit run ui/app.py"
echo.
echo Both services started!
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:8501
echo.
echo Press any key to exit...
pause > nul
