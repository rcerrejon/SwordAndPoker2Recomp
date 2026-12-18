@echo off
setlocal
pushd "%~dp0"
if not exist dist\windows-x64\SwordAndPokerRecomp.exe call build.bat || exit /b 1
if not "%~1"=="" goto args
if exist game-input\SwordAndPoker2.ipa goto standard
if exist sw2.ipa goto local
:args
popd
"%~dp0dist\windows-x64\SwordAndPokerRecomp.exe" %*
exit /b %errorlevel%
:standard
dist\windows-x64\SwordAndPokerRecomp.exe --ipa game-input\SwordAndPoker2.ipa
exit /b %errorlevel%
:local
dist\windows-x64\SwordAndPokerRecomp.exe --ipa sw2.ipa
exit /b %errorlevel%
