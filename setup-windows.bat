@echo off
REM ============================================================
REM  AI Reading Tutor - one-time Windows setup
REM  Run this from the ai-reading-tutor folder.
REM  Offers to auto-install missing programs using winget.
REM ============================================================
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo  ====================================
echo   AI Reading Tutor - Windows Setup
echo  ====================================
echo.

set NEED_RESTART=0

REM ── 1. Find a compatible Python (3.10 / 3.11 / 3.12) ───────
REM Python 3.13+ is too new: the AI libraries (Pillow, numpy,
REM faster-whisper) have no prebuilt packages for it yet.
set PY=
py -3.11 --version >nul 2>&1 && set PY=py -3.11
if not defined PY py -3.12 --version >nul 2>&1 && set PY=py -3.12
if not defined PY py -3.10 --version >nul 2>&1 && set PY=py -3.10
if not defined PY (
    for /f "tokens=2 delims=. " %%v in ('python --version 2^>^&1') do set PYMAJ=%%v
    for /f "tokens=3 delims=. " %%v in ('python --version 2^>^&1') do set PYMIN=%%v
    if "!PYMAJ!"=="3" (
        if "!PYMIN!"=="10" set PY=python
        if "!PYMIN!"=="11" set PY=python
        if "!PYMIN!"=="12" set PY=python
    )
)
if not defined PY (
    echo [MISSING] Python 3.11 not found ^(3.13 is too new for the AI libraries^).
    set /p INSTALLPY="  Install Python 3.11 automatically now? (Y/N): "
    if /i "!INSTALLPY!"=="Y" (
        winget install -e --id Python.Python.3.11 --accept-package-agreements --accept-source-agreements
        if errorlevel 1 (
            echo [ERROR] Automatic install failed. Install manually from:
            echo   https://www.python.org/downloads/release/python-3119/
            pause & exit /b 1
        )
        echo [OK] Python 3.11 installed.
        set NEED_RESTART=1
    ) else (
        echo Install Python 3.11 from https://www.python.org/downloads/release/python-3119/
        echo then run this script again.
        pause & exit /b 1
    )
)
if defined PY (
    for /f "tokens=2" %%v in ('%PY% --version 2^>^&1') do echo [OK] Using Python %%v
)

REM ── 2. Check Node.js ────────────────────────────────────────
node --version >nul 2>&1
if errorlevel 1 (
    echo [MISSING] Node.js not found.
    set /p INSTALLNODE="  Install Node.js LTS automatically now? (Y/N): "
    if /i "!INSTALLNODE!"=="Y" (
        winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements
        echo [OK] Node.js installed.
        set NEED_RESTART=1
    ) else (
        echo Install Node.js LTS from https://nodejs.org/ then run this script again.
        pause & exit /b 1
    )
) else (
    for /f %%v in ('node --version') do echo [OK] Node.js %%v
)

REM ── 3. Tesseract OCR ────────────────────────────────────────
set TESSERACT_EXE=C:\Program Files\Tesseract-OCR\tesseract.exe
if not exist "%TESSERACT_EXE%" (
    where tesseract >nul 2>&1
    if not errorlevel 1 (
        for /f "delims=" %%p in ('where tesseract') do set TESSERACT_EXE=%%p
    )
)
if exist "%TESSERACT_EXE%" (
    echo [OK] Tesseract OCR found
) else (
    echo [MISSING] Tesseract OCR not found ^(needed to read text from images^).
    set /p INSTALLTESS="  Install Tesseract automatically now? (Y/N): "
    if /i "!INSTALLTESS!"=="Y" (
        winget install -e --id UB-Mannheim.TesseractOCR --accept-package-agreements --accept-source-agreements
        if exist "C:\Program Files\Tesseract-OCR\tesseract.exe" (
            set TESSERACT_EXE=C:\Program Files\Tesseract-OCR\tesseract.exe
            echo [OK] Tesseract installed.
        ) else (
            echo [WARNING] Tesseract installed but not found at the usual path.
            echo           You may need to re-run this script after a restart.
        )
    ) else (
        echo [WARNING] Skipping - image reading will not work until installed.
    )
)

REM ── 4. Tesseract language data (English Hindi Gujarati Telugu)
REM Downloaded to the project's own tessdata folder, so NO admin
REM rights are needed. start.bat points Tesseract at this folder.
if not exist backend\tessdata mkdir backend\tessdata
for %%L in (eng hin guj tel) do (
    if not exist "backend\tessdata\%%L.traineddata" (
        echo Downloading OCR language data: %%L ...
        curl -L -s -o "backend\tessdata\%%L.traineddata" "https://github.com/tesseract-ocr/tessdata_fast/raw/main/%%L.traineddata"
        if errorlevel 1 (
            echo [WARNING] Could not download %%L language data - check internet.
        )
    )
)
echo [OK] OCR language data ready (en, hi, gu, te)

REM ── 5. ffmpeg (converts microphone recordings for Whisper) ──
where ffmpeg >nul 2>&1
if errorlevel 1 (
    echo [MISSING] ffmpeg not found ^(needed for reading practice^).
    set /p INSTALLFF="  Install ffmpeg automatically now? (Y/N): "
    if /i "!INSTALLFF!"=="Y" (
        winget install -e --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements
        echo [OK] ffmpeg installed ^(picked up automatically by start.bat^).
    ) else (
        echo [WARNING] Skipping - reading practice will not work until installed.
    )
) else (
    echo [OK] ffmpeg found
)

REM If we just installed Python/Node, PATH in THIS window is stale.
if "%NEED_RESTART%"=="1" (
    echo.
    echo  ============================================
    echo   Programs were just installed. Please CLOSE
    echo   this window and run setup-windows.bat AGAIN
    echo   to finish setup ^(new programs need a fresh
    echo   terminal to be found^).
    echo  ============================================
    pause & exit /b 0
)

REM ── 6. Python virtual environment + dependencies ────────────
echo.
echo Installing backend (this can take 5-15 minutes)...
cd backend
REM Recreate the venv if it was built with an incompatible Python
if exist venv (
    venv\Scripts\python.exe -c "import sys; exit(0 if sys.version_info[:2] in [(3,10),(3,11),(3,12)] else 1)" >nul 2>&1
    if errorlevel 1 (
        echo Old venv used an incompatible Python - rebuilding it...
        rmdir /s /q venv
    )
)
if not exist venv (%PY% -m venv venv)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet
REM --prefer-binary: always use prebuilt packages instead of
REM compiling from source (avoids needing Visual C++ Build Tools)
pip install --prefer-binary -r requirements-windows.txt
if errorlevel 1 (
    echo [ERROR] Python dependency install failed. Check your internet connection.
    pause & exit /b 1
)
echo [OK] Backend dependencies installed
cd ..

REM ── 7. Create .env tuned for this machine ───────────────────
if not exist .env (
    for /f "delims=" %%k in ('python -c "import secrets; print(secrets.token_hex(32))"') do set SECRET=%%k
    (
        echo APP_NAME="AI Reading Tutor"
        echo APP_ENV=development
        echo DEBUG=true
        echo SECRET_KEY=!SECRET!
        echo JWT_ALGORITHM=HS256
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30
        echo REFRESH_TOKEN_EXPIRE_DAYS=7
        echo DATABASE_URL=sqlite+aiosqlite:///./data/db/reading_tutor.db
        echo ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
        echo MAX_FILE_SIZE_MB=10
        echo UPLOAD_DIR=./uploads
        echo MODEL_CACHE_DIR=./model_cache
        echo WHISPER_MODEL_SIZE=base
        echo WHISPER_DEVICE=cpu
        echo WHISPER_COMPUTE_TYPE=int8
        echo TESSERACT_CMD=!TESSERACT_EXE!
        echo EASYOCR_LANGUAGES=en,hi
        echo PIPER_MODELS_DIR=./model_cache/piper
        echo PIPER_DEFAULT_VOICE=en_US-lessac-medium
        echo RATE_LIMIT_GENERAL=60/minute
        echo RATE_LIMIT_OCR=10/minute
        echo RATE_LIMIT_TTS=20/minute
        echo RATE_LIMIT_AUTH=5/minute
        echo LOG_LEVEL=INFO
        echo LOG_FILE=./logs/app.log
    ) > .env
    copy .env backend\.env >nul
    echo [OK] Created .env with a fresh secret key
) else (
    echo [OK] .env already exists - keeping it
)

REM ── 8. Frontend dependencies ────────────────────────────────
echo.
echo Installing frontend...
cd frontend
call npm install --no-audit --no-fund
if errorlevel 1 (
    echo [ERROR] npm install failed. Check your internet connection.
    pause & exit /b 1
)
echo [OK] Frontend dependencies installed
cd ..

echo.
echo  ============================================
echo   Setup complete!
echo   Start the app by double-clicking start.bat
echo   First launch downloads the Whisper model
echo   (~75 MB) - give it a couple of minutes.
echo  ============================================
pause
