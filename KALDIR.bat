@echo off
cd /d "%~dp0"
(py -3 uninstall.py || python uninstall.py) & pause & exit /b
