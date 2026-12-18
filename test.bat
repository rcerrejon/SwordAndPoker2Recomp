@echo off
setlocal
cd /d "%~dp0"
set "CFG=%~1"
if "%CFG%"=="" set CFG=Release
call build.bat %CFG% || exit /b 1
call tools\windows-env.bat || exit /b 1
ctest --test-dir build\%CFG% --output-on-failure
if errorlevel 1 exit /b 1
set "CARGO_HOME=%CD%\.local\cargo"
set "CARGO_TARGET_DIR=%CD%\.local\t"
cargo test --offline --locked --release --manifest-path .local\research\touchHLE\Cargo.toml --lib
exit /b %errorlevel%
