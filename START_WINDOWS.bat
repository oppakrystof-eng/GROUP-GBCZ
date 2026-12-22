@echo off
cd /d "%~dp0"
echo GROUP GBCZ - prvni spusteni
where py >nul 2>nul || (echo Neni nalezen Python. Nainstalujte Python 3 a zkuste znovu. & pause & exit /b 1)
py -m venv .venv
call .venv\Scripts\activate
py -m pip install -r requirements.txt
set /p GBCZ_ADMIN_USER=Admin uzivatel [admin]:
if "%GBCZ_ADMIN_USER%"=="" set GBCZ_ADMIN_USER=admin
set /p GBCZ_ADMIN_PASSWORD=Zadejte nove silne admin heslo:
set GBCZ_SECRET_KEY=
for /f "delims=" %%i in ('py -c "import secrets; print(secrets.token_hex(32))"') do set GBCZ_SECRET_KEY=%%i
py app.py
pause
