@echo off
setlocal
cd /d "%~dp0"
set "CFG=%~1"
if "%CFG%"=="" set CFG=Release
if not "%CFG%"=="Release" if not "%CFG%"=="Debug" exit /b 2
call tools\windows-env.bat || exit /b 1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools\prepare.ps1 || exit /b 1
cmake --preset %CFG% || exit /b 1
cmake --build build\%CFG% || exit /b 1
cmake --install build\%CFG% || exit /b 1
set "OUT=dist\windows-x64"
if "%CFG%"=="Debug" set "OUT=build\portable-debug"
rem Generate notices outside the live sandbox. touchHLE creates a log in its cwd.
set "RUNTIME=%CD%\%OUT%\runtime"
pushd "build\%CFG%"
"%RUNTIME%\touchHLE.exe" --copyright > "%RUNTIME%\THIRD-PARTY.txt" 2>&1
if errorlevel 1 exit /b 1
popd
if "%CFG%"=="Release" (
  .local\python\python.exe -I tools\package.py || exit /b 1
)
echo Ready: %OUT%\SwordAndPokerRecomp.exe
