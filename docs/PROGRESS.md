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

The last verified milestone is M12 within this scope. Next check long-session audio and memory on a separate test installation.
