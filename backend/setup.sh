#!/bin/bash

# Label Vision Backend Setup Script

echo "🚀 Setting up Label Vision Backend..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Check for Tesseract
if ! command -v tesseract &> /dev/null; then
    echo "⚠️  Tesseract OCR is not installed"
    echo "📖 Please install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki"
else
    echo "✓ Tesseract OCR found"
fi

# Copy .env file
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

# Create uploads directory
mkdir -p uploads logs

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "1. Update .env with your database credentials"
echo "2. Install PostgreSQL if not already installed"
echo "3. Run: python init_db.py"
echo "4. Start dev server: python main.py"
echo ""
echo "📚 API will be available at: http://localhost:8000"
echo "📖 Documentation at: http://localhost:8000/docs"
