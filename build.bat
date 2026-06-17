@echo off
REM Швидка збірка MSI інсталера
call .venv\Scripts\activate
pip install --upgrade cx_Freeze pygame
rmdir /s /q build dist 2>nul
python setup_msi.py bdist_msi
echo.
echo Готово! Файл MSI у dist\
dir dist\*.msi
