
@echo off
cd /d "%~dp0"

start "Celery Worker" cmd /k "celery -A celery_app.celery worker --loglevel=info --pool=solo"

timeout /t 3 /nobreak >nul

start "Celery Beat" cmd /k "celery -A celery_app.celery beat --loglevel=info"
