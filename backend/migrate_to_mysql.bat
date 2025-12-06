@echo off
REM ============================================================================
REM SmartShare - Huawei TaurusDB data seed (Windows)
REM Seeds data to the remote database defined in smartshare_backend\db_manager.py
REM This script does NOT change Django DATABASES settings.
REM ============================================================================

setlocal enabledelayedexpansion
cls

echo ============================================================================
echo  SmartShare - Seed Huawei TaurusDB
echo ============================================================================
echo.

REM Guard: must be run inside backend directory
if not exist "manage.py" (
    echo ERROR: Run this script inside the backend directory.
    pause
    exit /b 1
)

REM Step 1: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not available on PATH.
    pause
    exit /b 1
)
echo Python detected.

REM Step 2: Ensure PyMySQL (used by db_manager)
pip show PyMySQL >nul 2>&1
if errorlevel 1 (
    echo Installing PyMySQL...
    pip install PyMySQL -q
    if errorlevel 1 (
        echo ERROR: Failed to install PyMySQL.
        pause
        exit /b 1
    )
)
echo PyMySQL ready.

REM Step 3: Seed data to Huawei TaurusDB
python init_mysql_data.py
if errorlevel 1 (
    echo ERROR: Data seed failed. Check smartshare_backend\db_manager.py and network connectivity.
    pause
    exit /b 1
)

echo ---------------------------------------------------------------------------
echo  Data seed completed. Target: Huawei TaurusDB (db_manager config)
echo ---------------------------------------------------------------------------
echo.
pause
