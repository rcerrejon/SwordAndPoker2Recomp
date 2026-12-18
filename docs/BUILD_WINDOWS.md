# Windows x64 build and validation

## Prerequisites

Use Windows 11 x64, Visual Studio 2022 Build Tools with x64 C++ tools, redistributable files and Windows SDK, CMake 3.22+, Ninja, Git, 7z.exe, curl.exe, tar.exe and Windows PowerShell. Use a short writable checkout to limit nested Windows paths. The tested host used MSVC 14.44, SDK 10.0.26100.0, CMake 3.22.1 and Ninja from the installed Android SDK. No Android build is involved.

tools/windows-env.bat finds MSVC with vswhere and searches PATH then the local Android SDK for CMake and Ninja. tools/prepare.ps1 fetches pinned, SHA-256-checked CPython 3.14.4 embedded x64, Rust 1.95.0 components, Boost 1.81 headers and the upstream Windows resource package. Git checks the runtime commit, submodules and patch. Cargo uses Cargo.lock and a project-local cache. Downloads require network access on the first build. Build scripts make no persistent PATH or registry changes. Cached builds reuse .local. The original host build requires no user IPA.

## Commands from the repository root

```bat
build.bat
test.bat
test.bat Debug
run.bat --ipa "game-input\SwordAndPoker2.ipa" --analyze-only
run.bat --ipa "game-input\SwordAndPoker2.ipa" --windowed --verbose
```

For the supplied root-level file use sw2.ipa as the argument. Release installs into dist/windows-x64 and creates dist/SwordAndPokerRecomp-windows-x64.zip and a SHA-256 sidecar. Debug installs into build/portable-debug. Both use an optimized Rust runtime for ARM execution. The C++ host uses the requested configuration. CMake presets configure the host after dependency setup. Packaging consumes the CMake install manifest and generated runtime notices. Logs, config, captures, guest saves and game files are excluded. The build reproduces dependencies and steps, not necessarily byte-identical binaries.

## Inspection and testing

```bat
.local\python\python.exe -I tools\ipa\inspect_ipa.py --ipa sw2.ipa
.local\python\python.exe -I tools\validation\smoke.py --ipa sw2.ipa
```

test.bat rebuilds, runs CTest with synthetic archives and native launcher tests, then runs the Rust library tests. The smoke command is opt-in. It starts the real guest three times in a disposable copy with a private OpenAL wave sink, tests the viewport, mouse, fullscreen toggle, Escape, settings, gain and mute. Only measurements go to reports/smoke.json. Do not use Python -O for the smoke test. An interactive Windows desktop with an OpenGL driver is required. To check a live Windows audio session run build\Release\audio_meter.exe PID with the touchHLE child PID recorded in a verbose log. The meter reads only that PID on the default multimedia endpoint.

The smoke test checks the ZIP against its SHA-256 sidecar before extraction. It waits for the guest to load the save-slot screen resource following mouse input. Use --dist build/portable-debug for a local tree instead. The standalone inspector returns 0 for an eligible input, 2 for invalid data and 3 for a blocked bundle, encryption or unsupported architecture. The host also uses 1 for setup errors and forwards child exit codes. A nonzero result needs the matching log. Inspection success does not imply a rendered frame.

## Interactive regression

Run the first command to start a separate local test installation. Inspect .local/session/frame.png after each command and choose inputs for the actual screen. The middle lines illustrate taps separated by a delay and a drag in the default window. The card layout varies.

```bat
.local\python\python.exe -I tools\validation\session.py --start sw2.ipa
.local\python\python.exe -I tools\validation\session.py 160,314 1.5 161,295 --wait 1
.local\python\python.exe -I tools\validation\session.py 145,450,112,212
.local\python\python.exe -I tools\validation\session.py --quit
```

The first launch verifies and unpacks the portable ZIP. Subsequent launches reuse that copy and its test save, even after a new build. To test a different package, close the session and preserve the old .local/session under a different name first. Optional --seed accepts a test sandbox directory only on the first launch. Keep private captures, logs and saves out of Git and distribution. Never seed a personal installation.

## Runtime maintenance

Runtime source lives under .local/research/touchHLE at 8eb3418b3343bc1e3d1a330b55cb1d708a015721. Edit there, review git diff -- src inside that checkout and regenerate the tracked patch from the host root.

```bat
git -C .local/research/touchHLE diff --output=../../../patches/touchhle.patch -- src ":(exclude)src/lib.rs" ":(exclude)src/paths.rs"
git -C .local/research/touchHLE apply --cached --check ../../../patches/touchhle.patch
test.bat
```

The separate Android patch owns src/lib.rs and src/paths.rs. Regenerate it only from an Android-patched checkout using the same diff command with output patches/touchhle-android.patch and path arguments src/lib.rs src/paths.rs.

The check uses an unmodified upstream index as the base. Keep notices and line endings intact. If a local patch conflicts, preserve your edits and compare against a clean pinned checkout. Do not overwrite an existing sandbox to troubleshoot. Cargo currently warns about colliding PDB names for the upstream library and executable. The portable ZIP does not ship PDBs.
