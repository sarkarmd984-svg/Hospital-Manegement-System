@echo off
setlocal
chcp 65001 >nul
set "PACKAGE_DIR=%~dp0"
echo.
echo ================================================
echo   HMS FUTURE 3000 V3 - SAFE PROJECT UPDATE
echo ================================================
echo This updates project files only. PostgreSQL data is NOT deleted.
echo.
set /p TARGET=Enter existing project folder path: 
if "%TARGET%"=="" (
  echo No folder entered. Cancelled.
  pause
  exit /b 1
)
if not exist "%TARGET%\" (
  echo Folder not found: %TARGET%
  pause
  exit /b 1
)
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set "STAMP=%%i"
set "BACKUP=%TARGET%\_backup_before_V3_%STAMP%"
mkdir "%BACKUP%" 2>nul
if exist "%TARGET%\source" robocopy "%TARGET%\source" "%BACKUP%\source" /E /XD __pycache__ >nul
if exist "%TARGET%\sql" robocopy "%TARGET%\sql" "%BACKUP%\sql" /E >nul
if exist "%TARGET%\requirements.txt" copy /Y "%TARGET%\requirements.txt" "%BACKUP%\requirements_old.txt" >nul
robocopy "%PACKAGE_DIR%source" "%TARGET%\source" /E /XD __pycache__ >nul
if not exist "%TARGET%\sql" mkdir "%TARGET%\sql"
robocopy "%PACKAGE_DIR%sql" "%TARGET%\sql" /E >nul
copy /Y "%PACKAGE_DIR%requirements.txt" "%TARGET%\requirements.txt" >nul
copy /Y "%PACKAGE_DIR%run.bat" "%TARGET%\run.bat" >nul
copy /Y "%PACKAGE_DIR%README_BN.txt" "%TARGET%\README_BN.txt" >nul
if not exist "%TARGET%\.env" copy "%PACKAGE_DIR%.env.example" "%TARGET%\.env" >nul

echo.
echo Project files updated. Backup: %BACKUP%
echo Existing .env was preserved. PostgreSQL database was not touched or dropped.
echo.
cd /d "%TARGET%"
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Review the error above.
  pause
  exit /b 1
)
py -m py_compile source\main.py source\database.py source\security.py
if errorlevel 1 (
  echo Python validation failed.
  pause
  exit /b 1
)
echo V3 update and syntax validation completed.
echo Run run.bat to start HMS FUTURE 3000 V3.
pause
