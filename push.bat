@echo off
rem Publishes the website (index.html, questions.json, crops/, ...) to GitHub in one step.
rem Usage:  .\push.bat          (normal)
rem         .\push.bat force    (overwrite what is on GitHub with this folder)
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
  echo Git is not installed. Get it from https://git-scm.com/download/win and run this again.
  pause
  exit /b 1
)

if not exist ".git" git init -b main
git branch -M main

git remote get-url origin >nul 2>nul
if errorlevel 1 goto ask_url
goto commit

:ask_url
echo.
echo First time only: create an EMPTY repo on https://github.com/new , then paste its URL.
set /p URL=Repo URL (https://github.com/USER/REPO.git): 
git remote add origin %URL%

:commit
git add -A
git commit -m "Update %date% %time%" >nul 2>nul
if errorlevel 1 echo (nothing new to commit - pushing anyway)

if /i "%1"=="force" goto force
git push -u origin main
if errorlevel 1 goto failed
goto done

:force
git push -u --force origin main
if errorlevel 1 goto failed
goto done

:failed
echo.
echo Push failed. If GitHub says the remote has other work, run:  .\push.bat force
pause
exit /b 1

:done
echo.
echo Pushed! The site updates in about 1 minute.
pause
