@echo off
setlocal
python -B "%~dp0serve.py" --open
if errorlevel 1 (
  echo To watch without Python, open index.html in Edge or Chrome.
  pause
)
endlocal
