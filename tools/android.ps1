param([ValidateSet("arm64-v8a","x86_64")][string]$Abi="arm64-v8a")
$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\.."
$project = "$PWD"
$local = "$project\.local"
$sdk = $env:ANDROID_HOME
if (!$sdk) { $sdk = "$env:LOCALAPPDATA\Android\Sdk" }
$env:ANDROID_HOME = $sdk
$env:ANDROID_NDK_HOME = "$sdk\ndk\27.1.12297006"
$env:ANDROID_NDK = $env:ANDROID_NDK_HOME
$llvm = "$env:ANDROID_NDK_HOME\toolchains\llvm\prebuilt\windows-x86_64"
$bin = "$llvm\bin"
if (!(Test-Path "$bin\clang.exe")) { throw "Install Android NDK 27.1.12297006 under $sdk" }
$env:JAVA_HOME = "$env:ProgramFiles\Android\Android Studio\jbr"
if (!(Test-Path "$env:JAVA_HOME\bin\javac.exe")) { throw 'Android Studio JDK missing' }
. "$PSScriptRoot\prepare.ps1" -Android
$env:PATH = "$env:JAVA_HOME\bin;$bin;$env:PATH"
if ($Abi -eq 'arm64-v8a') {
    $target = 'aarch64-linux-android'
    $hash = 'de5e8fa5d955809891eea77682811fc90be705f78883bd94071e98f5a738d05b'
} else {
    $target = 'x86_64-linux-android'
    $hash = '77b8e2be4a6e784a63cd77de944864c8044ddf4d5c7d56f663ada8a38a8319c4'
}
if (!(Test-Path "$local\rust\lib\rustlib\$target\lib")) {
    $file = "rust-std-1.95.0-$target"
    Get-VerifiedArchive "https://static.rust-lang.org/dist/$file.tar.xz" "$file.tar.xz" $hash
    tar.exe -xf "$local\$file.tar.xz" -C "$local\rust" --strip-components 2 "$file/rust-std-$target"
    if ($LASTEXITCODE) { throw 'Rust target extraction failed' }
}
$env:CARGO_NDK_SYSROOT_LIBS_PATH = "$llvm\sysroot\usr\lib\$target"
$env:CARGO_TARGET_DIR = "$local\and"
$env:SAP_ABI = $Abi
$env:CMAKE_TOOLCHAIN_FILE = "$project\android\toolchain.cmake".Replace('\','/')
$env:CMAKE_GENERATOR = 'Ninja'
$env:CMAKE_BUILD_PARALLEL_LEVEL = '6'
$env:CARGO_BUILD_JOBS = '10'
$env:TARGET_CC = "$bin\clang.exe"
$env:TARGET_CXX = "$bin\clang++.exe"
$env:TARGET_AR = "$bin\llvm-ar.exe"
$env:TARGET_CFLAGS = "--target=$($target)24"
$env:TARGET_CXXFLAGS = $env:TARGET_CFLAGS
$key = $target.Replace('-','_').ToUpperInvariant()
Set-Item "env:CARGO_TARGET_$($key)_LINKER" "$bin\clang.exe"
Set-Item "env:CARGO_TARGET_$($key)_RUSTFLAGS" "-C link-arg=--target=$($target)24 -C link-arg=-Wl,-z,max-page-size=16384"
New-Item -ItemType Directory -Force "$source\target\$target\release" | Out-Null
cargo build --locked --release --lib --target $target --no-default-features --features "touchHLE_openal_soft_wrapper/static,sdl2/bundled"
if ($LASTEXITCODE) { throw 'Android runtime compilation failed' }
Set-Location $project
& "$local\python\python.exe" -I tools/package_android.py $Abi
if ($LASTEXITCODE) { throw 'APK packaging failed' }
