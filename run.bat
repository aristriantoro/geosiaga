@echo off
setlocal
cd /d "%~dp0"

title GeoSiaga - Analyze. Predict. Prepare.
echo ==================================================
echo   GeoSiaga - Disaster Intelligence Dashboard
echo   Starting Streamlit server...
echo ==================================================
echo.

if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

"%PYTHON_EXE%" -m streamlit run app.py
if errorlevel 1 (
    echo.
    echo [ERROR] Gagal menjalankan GeoSiaga.
    echo Pastikan Python dan dependencies sudah terinstal:
    echo   pip install -r requirements.txt
    pause
)
endlocal
