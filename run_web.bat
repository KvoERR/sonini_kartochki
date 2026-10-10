@echo off
echo Запуск тренажёра терминов в веб-режиме...
echo Откройте браузер: http://localhost:8550
echo.
python -m flet run main.py --web --port 8550
pause
