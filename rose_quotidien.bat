@echo off
REM Tâche du soir de Rose : vérifier les liens, faire la veille, effacer les comptes inactifs.
cd /d "%~dp0"
call venv\Scripts\activate.bat
python manage.py rose_quotidien
