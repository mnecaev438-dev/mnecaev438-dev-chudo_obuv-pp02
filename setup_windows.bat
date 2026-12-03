@echo off
chcp 65001 >nul
if not exist .env copy .env.example .env >nul
python -m pip install --upgrade pip
if exist requirements.txt python -m pip install -r requirements.txt
python src\setup_db.py
pause