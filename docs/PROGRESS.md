# Milestone ledger · 2026-12-18

Verified on the supplied v1.0 ARMv6 archive and one Windows x64 machine. A pass refers only to the stated criterion. Local reports, media, log files and build artifacts are deliberately excluded from Git.

| ID | Completion criterion | Status | Test and evidence | Remaining limits | Next task |
|---|---|---|---|---|---|
| M0 | Compare four routes and review licenses | Verified | RESEARCH, FEASIBILITY, LICENSING, ARCHITECTURE and stock probe | No native sources | Revisit only on new evidence |
| M1 | Build Debug and Release x64 hosts and pinned backend | Verified | test.bat and test.bat Debug, MSVC 14.44 and Cargo 1.95 | Same build host, upstream PDB warning | Clean second host |
| M2 | Static reports without modifying IPA | Verified | Synthetic binary/XML, thin/fat, malformed and encrypted fixtures. reports/ipa-analysis.json and sibling Markdown files, unchanged SHA-256 | One real build | Add more malformed fixtures |
| M3 | Initialize backend and enter original ARM | Verified | .local/victory.log records ARMv6 slice, CPU emulation and OpenGL | Stock backend asserts | Keep patch pinned |
| M4 | Enter guest UI and callbacks | Verified | Nib, audio thread, title screen and transitions observed | Several APIs partial | Check more lifecycle paths |
| M5 | Show a nonblank guest frame | Verified | EAGL readback at 320 × 480 and nonblank smoke check | No hardware reference image | Compare on another driver |
| M6 | Original menu selects a save slot | Verified | Game Start, three slots, introduction and map seen | Other menu entries untested | Exercise About |
| M7 | Mouse press, movement and release reach game | Verified | Win32 input drove card placement, charge use, stairs and floor selection. 30 down/up pairs in .local/floor-complete.log. Resize and bar rejection tested separately | No multi-touch test | Check portrait on mixed DPI |
| M8 | Complete an actual game encounter | Verified | Won all three B01F encounters across sessions and received the 100-gem bonus. .local/victory.png, .local/session/flush.png and .local/session/result.png | Through B02F entrance | Exercise later mechanics |
| M9 | Produce original audio and honor mute | Verified for measured output | MP3 and IMA4 queue logs, reports/smoke.json and reports/audio-meter.txt. Windows session peaks of 0.99 and 1.04249 | No subjective listening test | Check loop transitions and headroom |
| M10 | Restore gameplay after process restart | Verified | Slot A at 19/24 with 12 gems and again at B02F with 141 gems, 24/24 and two charges. Creating slot B and restarting preserved A. Matching hashes in reports/floor-validation.json and separate entries in .local/session/two-slots.png | Slot C unused | Check later checkpoints |
| M11 | Run a self-contained x64 package without game files | Verified locally | Manifest ZIP, CRC and sidecar, unpacked run on this PC. Loaded test save copied only after extraction | Not externally released | Test on clean Windows |
| M12 | Repeat launches and verify regression/shutdown behavior | Verified for first floor and smoke scope | Three starts from verified ZIP through slot resource load, three clean exits, window controls and settings. 277 FPS samples during floor run, median 30.0. Debug and Release each passed 2 CTest targets including 8 suite tests, plus 31 Rust tests | No soak test | Longer regression run |

Windows reached M12 within this scope. Long-session audio and memory testing remain open.

## Android follow-up · 2026-12-18

| Criterion | Status | Evidence | Next task |
|---|---|---|---|
| Build, sign and audit the ARM64 APK | Verified locally | build-android.bat, v2/v3 signature checks and reports/android-validation.json | Test install on hardware |
| Select, validate and retain a private IPA | Verified for v1.0 | System file picker, matching SHA-256 inside the emulator, five synthetic rejection tests and preserved previous import | Test a second document provider |
| Render the menu and complete a touch-driven encounter | Verified on API 37 emulator using ANGLE | .local/android-arm-game.log and private straight, reward and cleared map captures. ARM64 translation, 396 samples, median 29.99 FPS | Test a physical ARM64 device with its default GPU driver |
| Persist slot A and restore local backups | Verified on emulator | B01F, 17/24, 12 gems and one charge after restart, app update and private restore. Checksum failure tests passed | Repeat after later-floor progress |
| Audio and lifecycle | Partial | OpenAL initialization, MP3 submission and IMA4 decoding in the log. Back and Home exit the guest. The emulator had audio disabled | Listen on a phone and exercise interruptions |

The Android build also received a successful user report. The device model, driver and audio behavior were unspecified. The reproducible evidence above covers the emulator. Next record a physical ARM64 device run with audible output.

## Release preparation · 1.0.0

The Windows CLI and Android manifest report 1.0.0. The portable Windows ZIP includes the runtime and companion files. Android now produces one ARM64 APK with version code 2 and debugging disabled. The former emulator target and its local APK were retired. The build rejects the old emulator argument. The Java input and backup tests, APK signature verification and ARM64 ELF audit passed. Gameplay evidence above predates the 1.0.0 packaging changes.
