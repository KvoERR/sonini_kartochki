#!/bin/bash
echo "Запуск тренажёра терминов в веб-режиме..."
echo "Откройте браузер: http://localhost:8550"
echo ""
python3 -m flet run main.py --web --port 8550
