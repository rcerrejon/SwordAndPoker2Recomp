# SwordAndPokerRecomp

Run the original Sword & Poker 2 on Windows x64 or Android with a patched build of [touchHLE v0.3.0](https://github.com/touchHLE/touchHLE/tree/v0.3.0). Supply your own authorized, unencrypted IPA. The repository contains source code and runtime patches only.

## Build on Windows

| Target | Command | Local output | Guide |
|---|---|---|---|
| Windows x64 | `build.bat` | `dist/windows-x64/SwordAndPokerRecomp.exe` | [Windows setup](docs/BUILD_WINDOWS.md) |
| Android ARM64 | `build-android.bat` | `dist/android/SwordAndPokerRecomp-arm64-v8a.apk` | [Android setup](docs/ANDROID.md) |
| Android emulator | `build-android.bat x86_64` | `dist/android/SwordAndPokerRecomp-x86_64.apk` | [Emulator notes](docs/ANDROID.md#observed-results-and-limits) |

The first build downloads dependencies. To run the Windows version from this checkout, put your IPA at `game-input/SwordAndPoker2.ipa` and run `run.bat`. The script also recognizes `sw2.ipa` in the repository root.

## Android

Install the ARM64 test APK, choose **Select IPA**, then **Launch**. Android accepts the [verified v1.0 archive](docs/COMPATIBILITY.md#tested-material). **Save backups** stores all slots privately on the device. Uninstalling removes the imported IPA, saves and backups.

## Play on Windows

Extract the complete portable ZIP to a writable folder. Keep the executable, python, tools and runtime together. Double-click SwordAndPokerRecomp.exe and select or drop the IPA. Choose volume and fullscreen, then Launch. You can also drop an IPA directly on the executable. Use only trusted inputs.

Tap the title screen, then select Game Start. The left mouse button acts as one finger. Drag a card by holding the button and release to drop it. The game positions the held card above the pointer. Alt+Enter toggles fullscreen. Escape asks the runtime to quit. Let the game finish saving first.

```bat
SwordAndPokerRecomp.exe --ipa "D:\Games\SwordAndPoker2.ipa"
SwordAndPokerRecomp.exe --ipa "D:\Games\SwordAndPoker2.ipa" --analyze-only
SwordAndPokerRecomp.exe --ipa "D:\Games\SwordAndPoker2.ipa" --debug --log-file "logs\trial.log"
```

| Option | Behavior |
|---|---|
| --windowed / --fullscreen | Select initial display mode |
| --fit / --integer-scale | Fit the window preserving aspect or prefer integer multiples when space allows |
| --filter linear / nearest | Choose the final EAGL presentation filter |
| --vsync / --no-vsync | Request a swap interval of one or zero. Driver overrides may apply |
| --orientation portrait / landscape-left / landscape-right | Initial emulated orientation. The app can change it |
| --volume 0..100 / --mute | Set OpenAL listener gain or temporarily silence this launch |
| --verbose / --debug | Echo runtime logs and FPS. Debug also includes mouse positions and full Rust backtraces |
| --log-file PATH | Append to a .log or .txt file instead of the default timestamped log |
| --analyze-only | Run inspection and stop before CPU emulation |
| --help / --version | Print usage or version |

Reports are written under reports in the calling directory. Logs and settings are relative to the installed executable. Keep runtime/touchHLE_sandbox when updating. The launcher can open the save and log folders. Do not copy a used installation as a clean build.

## Compatibility and licensing

Windows testing covered Mystic Forest B01F, save recovery on B02F, mouse input, audio output and mute. Android emulator testing covered the first battle, touch input and save recovery with ANGLE. Full campaign completion and multiplayer remain unverified. See [test results](docs/PROGRESS.md) and [known issues](docs/KNOWN_ISSUES.md).

The host is MIT. Runtime patches are MPL-2.0 and the linked runtime is GPL-3.0-or-later. Builds are for local testing. Review the [license inventory](docs/LICENSING.md) before distributing binaries.
