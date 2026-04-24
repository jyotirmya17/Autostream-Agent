#!/bin/bash

echo "🚀 Starting AutoStream Agent setup..."

# 1. Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv || python -m venv venv

# 2. Activate virtual environment (Cross-platform logic)
echo "Activating virtual environment..."
if [ -d "venv/Scripts" ]; then
    # Windows (Git Bash / WSL / MSYS)
    source venv/Scripts/activate
else
    # Mac / Linux
    source venv/bin/activate
fi

# 3. Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# 4. Run the Streamlit app
echo "Starting Streamlit app..."
streamlit run frontend/streamlit_app.py
