@echo off
setlocal

if exist .venv (
  echo .venv already exists. Delete it first if you want a clean environment.
  exit /b 1
)

py -3.11 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip --timeout 300
python -m pip install -r backend\requirements.txt --timeout 600 --retries 10 --prefer-binary
python -m pip install -r frontend\requirements.txt --timeout 600 --retries 10 --prefer-binary
copy /Y .env.example .env >nul

echo.
echo Setup complete. Add your OPENAI_API_KEY to .env before starting the application.
endlocal
