# Windows v1.1.0 source and rebuild instructions

Download the [tagged source archive](https://github.com/rcerrejon/SwordAndPoker2Recomp/archive/refs/tags/v1.1.0.zip) and follow [the Windows build guide](BUILD_WINDOWS.md). The host, inspector, build scripts and runtime patches are in the archive. Run `build.bat` from the extracted directory. The first build retrieves the following dependencies. No game files are required.

* [touchHLE v0.3.0 source](https://github.com/touchHLE/touchHLE/tree/8eb3418b3343bc1e3d1a330b55cb1d708a015721) plus the [shared patch](../patches/touchhle.patch) and [Windows data path patch](../patches/touchhle-recomplauncher.patch). The [bootstrap script](../tools/prepare.ps1) checks the revision, initializes the pinned submodules and applies the patches.
* Native sources include [SDL2](https://github.com/libsdl-org/SDL/tree/07d0f51fa292895443f563f0cbde4cb3802d87fa), [Dynarmic](https://github.com/touchHLE/dynarmic/tree/e0f6bd9d0b48ed6e536672c0c9abbe87961be861), [OpenAL Soft](https://github.com/kcat/openal-soft/tree/23c8a35505fe6ab7a5c87754911a133b23ac75cf), [stb](https://github.com/nothings/stb/tree/9f1776a36d2a3d63c52f705c3a84b372cfed4340) and [Boost 1.81.0](https://archives.boost.io/release/1.81.0/source/boost_1_81_0.7z).
* Cargo downloads [the locked Rust sources](https://github.com/touchHLE/touchHLE/blob/8eb3418b3343bc1e3d1a330b55cb1d708a015721/Cargo.lock) into `.local/cargo`, including [rust-sdl2](https://github.com/touchHLE/rust-sdl2/tree/b67f98fe6a147773b6f05d50ae775d9fe16561e7).
* See the [guest library sources and build scripts](https://github.com/touchHLE/touchHLE/blob/8eb3418b3343bc1e3d1a330b55cb1d708a015721/touchHLE_dylibs/README.md), [font distribution](https://github.com/touchHLE/touchHLE/tree/8eb3418b3343bc1e3d1a330b55cb1d708a015721/touchHLE_fonts) and [CPython 3.14.4](https://github.com/python/cpython/tree/v3.14.4).

The shared build checkout for v1.1.0 also had the [Android patch](../patches/touchhle-android.patch) applied. Its Android-specific code is excluded from Windows builds.

To relink the runtime with a modified native dependency, work in the prepared `.local/research/touchHLE` tree. From an x64 MSVC developer prompt at the project root, after modifying the relevant vendor source, build with a fresh target directory to avoid cached native objects.

```bat
set "PATH=%CD%\.local\rust\bin;%PATH%"
set "CARGO_HOME=%CD%\.local\cargo"
set "CARGO_TARGET_DIR=%CD%\.local\relinked"
cargo build --locked --release --bin touchHLE --manifest-path .local\research\touchHLE\Cargo.toml
```

In a separate extraction of the Windows package, replace `runtime/touchHLE.exe` with `.local/relinked/release/touchHLE.exe`. Keep the companion libraries and [notices](LICENSING.md) with the executable.
