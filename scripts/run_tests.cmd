@echo off
call .venv\Scripts\activate
python -m pytest backend\tests -v
