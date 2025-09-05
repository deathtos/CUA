@echo off
echo ========================================
echo Computer Use Agent POC - Manual Setup Helper
echo ========================================
echo.

REM Activate virtual environment if it exists
if exist venv (
    call venv\Scripts\activate.bat
) else (
    echo Creating virtual environment first...
    python -m venv venv
    call venv\Scripts\activate.bat
)

echo.
echo This script will help you install packages manually.
echo.
echo ========================================
echo Step 1: Core Dependencies
echo ========================================
echo.

echo Upgrading pip and installing build tools...
python -m pip install --upgrade pip setuptools wheel

echo.
echo ========================================
echo Step 2: Installing packages individually
echo ========================================
echo.

echo [1/6] Installing python-dotenv...
pip install python-dotenv --no-cache-dir
if errorlevel 1 (
    echo Failed to install python-dotenv
    echo Trying with --no-binary flag...
    pip install --no-binary :all: python-dotenv
)

echo.
echo [2/6] Installing Pillow...
pip install Pillow --no-cache-dir
if errorlevel 1 (
    echo Failed to install Pillow
    echo You may need to install it from a wheel file
)

echo.
echo [3/6] Installing azure-identity...
pip install azure-identity --no-cache-dir
if errorlevel 1 (
    echo Failed to install azure-identity
    echo Trying older version...
    pip install azure-identity==1.14.0
)

echo.
echo [4/6] Installing OpenAI SDK...
pip install openai --no-cache-dir
if errorlevel 1 (
    echo Failed to install openai
    echo Trying older version...
    pip install openai==1.10.0
)

echo.
echo [5/6] Installing Playwright...
pip install playwright --no-cache-dir
if errorlevel 1 (
    echo Failed to install playwright
    echo Trying older version...
    pip install playwright==1.39.0
)

echo.
echo [6/6] Installing Streamlit...
pip install streamlit --no-cache-dir
if errorlevel 1 (
    echo Failed to install streamlit
    echo Trying older version...
    pip install streamlit==1.28.0
)

echo.
echo ========================================
echo Step 3: Installing Playwright browsers
echo ========================================
echo.

playwright install chromium
if errorlevel 1 (
    echo.
    echo Playwright browser installation failed.
    echo Please run manually: playwright install chromium
)

echo.
echo ========================================
echo Step 4: Environment setup
echo ========================================
echo.

if not exist .env (
    if exist .env.template (
        copy .env.template .env
        echo Created .env file from template
    )
)

echo.
echo ========================================
echo Installation Summary
echo ========================================
echo.
echo Checking installed packages...
python -c "import streamlit; print('✓ Streamlit:', streamlit.__version__)" 2>nul || echo ✗ Streamlit not found
python -c "import openai; print('✓ OpenAI:', openai.__version__)" 2>nul || echo ✗ OpenAI not found
python -c "import playwright; print('✓ Playwright installed')" 2>nul || echo ✗ Playwright not found
python -c "from azure.identity import DefaultAzureCredential; print('✓ Azure Identity installed')" 2>nul || echo ✗ Azure Identity not found
python -c "import dotenv; print('✓ Python-dotenv installed')" 2>nul || echo ✗ Python-dotenv not found
python -c "import PIL; print('✓ Pillow installed')" 2>nul || echo ✗ Pillow not found

echo.
echo Setup complete! 
echo.
echo If any packages failed to install, you may need to:
echo 1. Install Microsoft Visual C++ Build Tools
echo    Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
echo 2. Try installing packages without binaries:
echo    pip install --no-binary :all: [package-name]
echo 3. Download wheel files manually from https://pypi.org
echo.
pause