@echo off
chcp 65001 >nul
if not exist .env copy .env.example .env >nul
python src\main.py  