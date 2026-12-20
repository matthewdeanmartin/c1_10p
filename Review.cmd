@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
uv run --no-project --python 3.14 python -X utf8 -B tools/desk.py
if errorlevel 1 pause
