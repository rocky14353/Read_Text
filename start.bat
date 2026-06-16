@echo off
REM ============================================================
REM  AI Reading Tutor - start backend + frontend
REM  Opens two terminal windows, then the app in your browser.
REM ============================================================
cd /d "%~dp0"

if not exist backend\venv (
    echo [ERROR] Run setup-windows.bat first!
    pause & exit /b 1
)

echo Starting backend (FastAPI on port 8000)...
REM TESSDATA_PREFIX points Tesseract at the project's own language
REM files (eng/hin/guj/tel) downloaded by setup-windows.bat.
start "Reading Tutor - Backend" cmd /k "cd /d "%~dp0backend" && set TESSDATA_PREFIX=%~dp0backend\tessdata&& call venv\Scripts\activate.bat && uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo Starting frontend (Vite on port 3000)...
start "Reading Tutor - Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo Waiting for servers to boot...
timeout /t 8 /nobreak >nul
start http://localhost:3000

echo.
echo  App is running at http://localhost:3000
echo  Close the two terminal windows to stop it.
echo  (First run: Whisper model ~75 MB downloads in the
echo   backend window - reading practice works after that.)
