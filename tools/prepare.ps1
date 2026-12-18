# Shared dependency bootstrap. All caches and build products stay project-local.
param([switch]$Android)
$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\.."
$root = "$PWD\.local"
$source = "$root\research\touchHLE"
$patch = "$PWD\patches\touchhle.patch"
$revision = '8eb3418b3343bc1e3d1a330b55cb1d708a015721'
New-Item -ItemType Directory -Force "$root\research" | Out-Null

function Get-VerifiedArchive($Url, $Name, $Hash) {
    $file = "$root\$Name"
    if (!(Test-Path $file) -or (Get-FileHash $file).Hash -ne $Hash) {
        curl.exe -fsSL --retry 3 $Url -o $file
        if ($LASTEXITCODE -or (Get-FileHash $file).Hash -ne $Hash) {
            throw "Could not verify $Name"
        }
    }
}

if (!(Test-Path "$root\python\python.exe")) {
    Get-VerifiedArchive 'https://www.python.org/ftp/python/3.14.4/python-3.14.4-embed-amd64.zip' python.zip 'cda80a9b1e75c0f1b4f9872ca1b417f0d19bce32facc811aea9180e70fad5fb9'
    Expand-Archive "$root\python.zip" "$root\python" -Force
}
if (!(Test-Path "$root\backend\COPYING.txt")) {
    Get-VerifiedArchive 'https://github.com/touchHLE/touchHLE/releases/download/v0.3.0/touchHLE_v0.3.0_Windows_x86_x64.zip' touchHLE.zip 'a8663197dcd13d8fa4dcac3ff7d105b8cf54f0161e38d5d64b2b8ebd0df5a3d7'
    Expand-Archive "$root\touchHLE.zip" "$root\backend" -Force
}

$env:PATH = "$root\rust\bin;$env:PATH"
if (!(Test-Path "$root\rust\bin\cargo.exe")) {
    $hashes = @{
        rustc = '4cb1f3b578adc6541cbe13a6f85f1fd8c0ce643d90b506a36dee24c680864c67'
        'rust-std' = '7c659bdc88646e7e1befa370881bd311be87b26f006933a28b40dcab2f7cc832'
        cargo = 'cab2606cb2d0aa31c55d50512fe07a9f15e893227566fbeb448306760cd0d2bf'
    }
    New-Item -ItemType Directory -Force "$root\rust" | Out-Null
    foreach ($part in 'rustc','rust-std','cargo') {
        $file = "$part-1.95.0-x86_64-pc-windows-msvc"
        Get-VerifiedArchive "https://static.rust-lang.org/dist/$file.tar.xz" "$file.tar.xz" $hashes[$part]
        tar.exe -xf "$root\$file.tar.xz" -C "$root\rust" --strip-components 2 "$file/$part*"
        if ($LASTEXITCODE) { throw "Cannot extract $part" }
    }
}
if (!(Test-Path "$source\.git")) {
    git clone -c core.autocrlf=false --depth 1 --branch v0.3.0 https://github.com/touchHLE/touchHLE.git $source
    if ($LASTEXITCODE) { throw 'touchHLE clone failed' }
}
Set-Location $source
if ((git rev-parse HEAD) -ne $revision) { throw 'Unexpected touchHLE revision' }
git -c core.longpaths=true submodule update --init --depth 1 --jobs 4
if ($LASTEXITCODE) { throw 'Submodule checkout failed' }
if (!(Test-Path vendor/boost/boost/version.hpp)) {
    Get-VerifiedArchive 'https://archives.boost.io/release/1.81.0/source/boost_1_81_0.7z' boost.7z 'd7bc4e2a2aee374a8c24832cacfed1265680c1e824d09fab3e00f87508155353'
    7z.exe x "$root\boost.7z" -ovendor 'boost_1_81_0/boost/*' 'boost_1_81_0/LICENSE_1_0.txt' -y
    if ($LASTEXITCODE) { throw 'Boost extraction failed' }
    Rename-Item vendor/boost_1_81_0 boost
}
git -c core.safecrlf=false diff --quiet -- src
if ($LASTEXITCODE -eq 0) {
    git apply --whitespace=nowarn $patch
    if ($LASTEXITCODE) { throw 'Runtime patch failed' }
}
git -c core.safecrlf=false apply --reverse --check $patch
if ($LASTEXITCODE) { throw 'Local runtime differs from patch. Preserve edits and refresh the patch or use a clean checkout.' }
$env:CARGO_HOME = "$root\cargo"
$env:CARGO_NET_GIT_FETCH_WITH_CLI = "true"
$env:CARGO_TARGET_DIR = "$root\t"
$env:CMAKE_BUILD_PARALLEL_LEVEL = '10'
$env:CARGO_BUILD_JOBS = '12'
if ($Android) {
    $mobilePatch = "$PSScriptRoot\..\patches\touchhle-android.patch"
    git -c core.safecrlf=false diff --quiet -- src/lib.rs
    if ($LASTEXITCODE -eq 0) {
        git apply --whitespace=nowarn $mobilePatch
        if ($LASTEXITCODE) { throw 'Android runtime patch failed' }
    }
    git -c core.safecrlf=false apply --reverse --check $mobilePatch
    if ($LASTEXITCODE) { throw 'Android runtime differs from the patch. Preserve local changes.' }
    return
}
$launcherPatch = "$PSScriptRoot\..\patches\touchhle-recomplauncher.patch"
if (!(Select-String -Path src/paths.rs -SimpleMatch 'RECOMPLAUNCHER_DATA' -Quiet)) {
    git apply $launcherPatch
    if ($LASTEXITCODE) { throw 'Windows data path patch failed' }
}
git -c core.safecrlf=false apply --reverse --check $launcherPatch
if ($LASTEXITCODE) { throw 'Windows data path differs from the patch. Preserve local changes.' }
cargo build --locked --release --bin touchHLE
if ($LASTEXITCODE) { throw 'Runtime compilation failed' }
