@echo off
echo ========================================
echo Computer Use Agent POC - Alternative Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo Python found. Proceeding with setup...
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip, setuptools, and wheel
echo Upgrading pip, setuptools, and wheel...
python -m pip install --upgrade pip setuptools wheel

REM Install Microsoft C++ Build Tools dependencies if needed
echo.
echo Installing packages one by one to avoid conflicts...
echo.

REM Install core packages individually
echo Installing python-dotenv...
pip install python-dotenv

echo Installing Pillow...
pip install Pillow

echo Installing azure-identity...
pip install azure-identity

echo Installing OpenAI...
pip install openai

echo Installing Playwright...
pip install playwright

echo Installing Streamlit...
pip install streamlit

REM Install Playwright browsers
echo.
echo Installing Playwright browsers...
playwright install chromium
if errorlevel 1 (
    echo Warning: Playwright browsers installation had issues
    echo You may need to run: playwright install chromium
)

REM Copy .env template if .env doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.template .env
    echo.
    echo IMPORTANT: Please edit the .env file with your Azure OpenAI credentials
)

echo.
echo ========================================
echo Setup completed!
echo ========================================
echo.
echo Next steps:
echo 1. Edit the .env file with your Azure OpenAI credentials
echo 2. Run 'run.bat' to start the application
echo.
echo If you encountered any errors, try:
echo - Installing Visual C++ Build Tools
echo - Running: pip install --no-binary :all: [package-name]
echo.
pause