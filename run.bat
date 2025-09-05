@echo off
echo Starting Computer Use Agent POC...
echo.

REM Check if virtual environment exists
if not exist venv (
    echo Virtual environment not found. Running setup first...
    call setup.bat
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist .env (
    echo Error: .env file not found!
    echo Please copy .env.template to .env and add your credentials
    pause
    exit /b 1
)

REM Run the Streamlit app
echo Launching Streamlit app...
echo.
echo The app will open in your default browser.
echo To stop the app, press Ctrl+C in this window.
echo.
streamlit run app.py --server.port 8501 --server.address localhost

pause