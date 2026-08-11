@echo off
setlocal
cd /d "%~dp0.."
call .venv\Scripts\activate
set PYTHONPATH=%CD%
python -m streamlit run frontend\app.py
endlocal
