@echo off
echo Откройте VS Code и запустите Live Server для папки frontend
echo Или используйте Python HTTP сервер:
echo.

cd frontend
python -m http.server 8080

pause