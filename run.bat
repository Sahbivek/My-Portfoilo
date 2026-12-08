@echo off
REM One-click local start: sets up the environment on first run, then starts the site.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  python -m venv .venv || goto :error
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :error
)

".venv\Scripts\python.exe" manage.py migrate --noinput || goto :error
".venv\Scripts\python.exe" manage.py seed_demo

echo.
echo  Portfolio : http://127.0.0.1:8000/
echo  Admin     : http://127.0.0.1:8000/admin/
echo  Press Ctrl+C to stop.
echo.
start "" http://127.0.0.1:8000/
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
goto :eof

:error
echo Setup failed. See the messages above.
pause
