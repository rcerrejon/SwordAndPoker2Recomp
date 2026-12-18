# SwordAndPokerRecomp

Windows x64 compatibility host for the original Sword & Poker 2. Bring your own authorized IPA. This project runs the original ARM instructions with a patched build of [touchHLE v0.3.0](https://github.com/touchHLE/touchHLE/tree/v0.3.0). It contains no game data.

**Verified scope** — version 1.0, ARMv6 on Windows 11 with an RTX 4090. Testing covered the title, menus, mouse-driven combat, a full clear of Mystic Forest B01F and a restart into B02F with 141 gems. Audio output and mute were measured. Full campaign completion, multiplayer and subjective audio fidelity remain unverified. See [compatibility](docs/COMPATIBILITY.md).

## Play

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

## Build from source

Run build.bat, test.bat and run.bat in the repository. The last command checks game-input/SwordAndPoker2.ipa then sw2.ipa, or opens the selector. Use run.bat --ipa "path" for another location. See [Windows build](docs/BUILD_WINDOWS.md) and [licenses](docs/LICENSING.md). The host is MIT. The runtime patch is MPL-2.0 and the linked runtime executable is GPL-3.0-or-later. The ZIP is intended for local use.
