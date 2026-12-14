@echo off
setlocal
set "sources=app.py src Spike"
if "%~1"=="format" goto format
if "%~1"=="lint" goto lint
if "%~1"=="typecheck" goto typecheck
if "%~1"=="test" goto test
if "%~1"=="check" goto check
echo Verwendung: make.bat [format ^| lint ^| typecheck ^| test ^| check]
exit /b 1

:format
python -m isort %sources% || exit /b 1
python -m black %sources%
exit /b %errorlevel%

:lint
python -m pylint %sources%
exit /b %errorlevel%

:typecheck
echo Type Hints und Pyright sind aus Issue 118 ausgeklammert.
exit /b 0

:test
echo Die Unit-Tests werden im separaten Testbranch gepflegt.
exit /b 0

:check
python -m isort --check-only %sources% || exit /b 1
python -m black --check %sources% || exit /b 1
call "%~f0" lint
exit /b %errorlevel%
