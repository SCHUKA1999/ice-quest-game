@echo off
echo Запуск Python сервера (Flask)...
echo.

cd backend
call venv\Scripts\activate.bat
python app.py

pause