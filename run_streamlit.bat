@echo off
cd /d "%~dp0"
echo Starting Pharmacy Safety app at http://localhost:8501
python -m streamlit run ui/streamlit_app.py
pause
