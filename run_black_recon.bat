@echo off
set "PYTHON_PATH=%~dp0core\.venv_req\Scripts\python.exe"
set "ENTRY_PATH=%~dp0black_recon.py"

if not exist "%PYTHON_PATH%" (
  echo Python executable not found at "%PYTHON_PATH%"
  exit /b 1
)

"%PYTHON_PATH%" "%ENTRY_PATH%" %*
