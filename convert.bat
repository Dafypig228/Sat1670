  @echo off
cd /d "%~dp0"
if "%GEMINI_API_KEY%"=="" (
  set /p GEMINI_API_KEY=Paste your Gemini API key: 
)
python -m pip install -q -r requirements.txt
python pipeline.py --input raw_photos %*
pause
