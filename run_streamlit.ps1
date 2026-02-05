# Run from project root. Usage: .\run_streamlit.ps1
Set-Location $PSScriptRoot
Write-Host "Starting Pharmacy Safety app at http://localhost:8501"
python -m streamlit run ui/streamlit_app.py
