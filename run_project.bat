@echo off
echo ========================================
echo ADR Prediction System Setup
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Failed to create virtual environment.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Failed to activate virtual environment.
    pause
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

REM Setup Django project
echo Setting up Django project...
cd src

REM Create database migrations
echo Creating database migrations...
python manage.py makemigrations
if errorlevel 1 (
    echo Failed to create migrations.
    pause
    exit /b 1
)

REM Apply migrations
echo Applying migrations...
python manage.py migrate
if errorlevel 1 (
    echo Failed to apply migrations.
    pause
    exit /b 1
)

REM Load sample data
echo Loading sample data...
python manage.py load_sample_data
if errorlevel 1 (
    echo Failed to load sample data.
    pause
    exit /b 1
)

REM Create superuser (optional)
echo.
set /p create_superuser="Create superuser? (y/n): "
if /i "%create_superuser%"=="y" (
    python manage.py createsuperuser
)

REM Run development server
echo.
echo Starting development server...
echo.
echo ========================================
echo ADR Prediction System is now running!
echo ========================================
echo.
echo Access the system at: http://localhost:8000
echo Admin interface: http://localhost:8000/admin
echo Demo credentials: demo/demo123
echo.
echo Press Ctrl+C to stop the server.
echo ========================================
echo.

python manage.py runserver

REM Deactivate virtual environment on exit
call venv\Scripts\deactivate.bat