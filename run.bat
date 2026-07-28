@echo off
cd /d "%~dp0"

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt

if not exist ".env" (
    echo Copying .env.example -^> .env
    copy .env.example .env
)

echo Starting Streamlit app on http://localhost:8501 ...
python run.py app
