@echo off
REM Label Vision Backend Setup Script for Windows

echo 🚀 Setting up Label Vision Backend...

REM Check Python version
python --version
echo ✓ Python found

REM Create virtual environment
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo 📚 Installing dependencies...
pip install -r requirements.txt

REM Copy .env file
if not exist ".env" (
    echo ⚙️  Creating .env file...
    copy .env.example .env
    echo ⚠️  Please update .env with your configuration
)

REM Create directories
if not exist "uploads" mkdir uploads
if not exist "logs" mkdir logs

echo.
echo ✅ Setup complete!
echo.
echo 📝 Next steps:
echo 1. Update .env with your database credentials
echo 2. Install PostgreSQL if not already installed
echo 3. Run: python init_db.py
echo 4. Start dev server: python main.py
echo.
echo 📚 API will be available at: http://localhost:8000
echo 📖 Documentation at: http://localhost:8000/docs
