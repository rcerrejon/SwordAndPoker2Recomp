# SwordAndPokerRecomp

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

Run the original Sword & Poker 2 on Windows x64 or Android ARM64 with a patched build of [touchHLE v0.3.0](https://github.com/touchHLE/touchHLE/tree/v0.3.0). Supply your own authorized, unencrypted IPA. Neither package includes the game.

## Downloads

| GitHub release | File under **Assets** |
|---|---|
| [Windows x64 · v1.0.0](https://github.com/rcerrejon/SwordAndPoker2Recomp/releases#release-android-v1.0.0) | `SwordAndPokerRecomp-windows-x64.zip` |
| [Android ARM64 · v1.0.0](https://github.com/rcerrejon/SwordAndPoker2Recomp/releases#release-android-v1.0.0) | `SwordAndPokerRecomp-arm64-v8a.apk` |

The source checkout excludes `dist/`. Choose the platform package on the release page. GitHub's automatic source archives require a local build.

## RecompLauncher

The Windows profile is included in new builds after v1.0.0. Extract the complete ZIP. In [RecompLauncher](https://recomplauncher.com), enable **Settings → Developers → Developer tools**, choose **Add a build** and select the folder containing `SwordAndPokerRecomp.exe` and `recomplauncher.json`. In Easy Setup, choose your own unencrypted [v1.0 IPA](docs/COMPATIBILITY.md#tested-material). Leave it in place and press **Play**. Skipping Easy Setup opens the normal picker.

If Developer tools are unavailable, use the standalone instructions below. The v1.0.0 download predates this profile.

Use the game's settings in RecompLauncher to adjust display, sound and diagnostics. Automatic window mode follows Desktop or Big Picture. Use the mouse to play. The **Open Save Folder** and **Open Logs Folder** buttons point inside `recompdata/`. These sessions keep separate settings and saves. Existing standalone saves stay where they are and are never imported automatically.

On Android, Play opens the app. Use **Select IPA** in the Android file picker. Saves stay private to the app.

## Android

Install the ARM64 APK, choose **Select IPA**, then **Launch**. Android accepts the [verified v1.0 archive](docs/COMPATIBILITY.md#tested-material). **Save backups** stores all slots privately on the device. Uninstalling removes the imported IPA, saves and backups.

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

## Build from source on Windows

| Target | Command | Guide |
|---|---|---|
| Windows x64 | `build.bat` | [Windows setup](docs/BUILD_WINDOWS.md) |
| Android ARM64 | `build-android.bat` | [Android setup](docs/ANDROID.md) |

The first build downloads dependencies. To run the Windows version from this checkout, put your IPA at `game-input/SwordAndPoker2.ipa` and run `run.bat`. The script also recognizes `sw2.ipa` in the repository root.

## Compatibility and licensing

Windows testing covered Mystic Forest B01F, save recovery on B02F, mouse input, audio output and mute. Android emulator testing covered the first battle, touch input and save recovery with ANGLE. Full campaign completion and multiplayer remain unverified. See [test results](docs/PROGRESS.md) and [known issues](docs/KNOWN_ISSUES.md).

The host is MIT. Runtime patches are MPL-2.0 and the linked runtime is GPL-3.0-or-later. Review the [license inventory](docs/LICENSING.md) before distributing binaries.
