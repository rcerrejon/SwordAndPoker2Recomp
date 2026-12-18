# Windows and Android handoff · 2026-12-18

Read [AGENTS.md](../AGENTS.md) and [the milestone ledger](PROGRESS.md), then run `git status --short --branch`. Preserve existing changes and personal application state.

## Current baseline

* Windows x64 reached M12 within the [tested scope](COMPATIBILITY.md). The first floor was cleared, slot A restored at B02F and slot B remained independent. Long sessions, audible fidelity and other machines still need testing.
* Both Android ABIs reached the original map on an API 37 emulator using ANGLE. ARM64 ran through translation. A touch-driven victory against Mandragora, private backup and restart retained 17/24, 12 gems and one charge. The user also reported success. Device-specific details remain open.
* The Android emulator's default GLES1 driver crashed in framebuffer deletion. Follow [Android setup](ANDROID.md) for the tested driver configuration. The runtime closes when the app becomes inactive. Reload from the original save slot.
* The shared touchHLE patch and Android-only patch are separate. Check them against the pinned upstream index before updating. Keep the local Android signing key for app upgrades. Keep IPA files, builds, keys, logs, saves and captures out of Git.

## Integration checks

The Windows suite passed both CTest targets (including eight project tests) and 31 Rust tests. Three isolated launches reached the guest save-slot resource, registered audio peaks of 24346, 0 and 25235 and exited cleanly. Both Android packages passed the Java input and snapshot tests during their builds, signature checks and the pre-merge package audit. See [Windows build instructions](BUILD_WINDOWS.md) and [Android installation and testing](ANDROID.md).

Run the following from the repository root. The smoke test needs an authorized IPA and runs in a disposable copy. The final audit requires both Android builds.

```bat
test.bat
.local\python\python.exe -I tools\validation\smoke.py --ipa game-input\SwordAndPoker2.ipa
build-android.bat
build-android.bat x86_64
.local\python\python.exe -I tools\validation\android.py
```

## Next checks

1. On a physical ARM64 device, record the Android version, GPU driver, touch behavior, audible music and effects, background transitions and private save recovery.
2. On Windows, use an isolated QA installation to test longer play, memory growth and audio loops past B02F. The prior combat session meter peaked above unity. Listen for distortion.
3. Review corresponding-source and dependency obligations in [Licensing](LICENSING.md) before publishing binary builds.
