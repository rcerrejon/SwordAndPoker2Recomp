@echo off
if not defined VSCMD_VER (
  for /f "usebackq tokens=*" %%V in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do call "%%V\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64
)
if exist ".local\rust\bin\cargo.exe" set "PATH=%CD%\.local\rust\bin;%PATH%"
where cmake >nul 2>nul
if errorlevel 1 for /d %%C in ("%LOCALAPPDATA%\Android\Sdk\cmake\*") do set "PATH=%%~fC\bin;%PATH%"
where ninja >nul 2>nul
if errorlevel 1 for /d %%C in ("%LOCALAPPDATA%\Android\Sdk\cmake\*") do set "PATH=%PATH%;%%~fC\bin"
for %%T in (cmake ninja cl git) do (where %%T >nul 2>nul || (echo Missing %%T & exit /b 1))
exit /b 0

