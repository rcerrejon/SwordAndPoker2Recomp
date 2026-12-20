# Windows and Android handoff · 2026-12-18

Read [AGENTS.md](../AGENTS.md) and [the milestone ledger](PROGRESS.md), then run `git status --short --branch`. Preserve existing changes and personal application state.

## Current baseline

* Windows x64 reached M12 within the [tested scope](COMPATIBILITY.md). The first floor was cleared, slot A restored at B02F and slot B remained independent. Long sessions, audible fidelity and other machines still need testing.
* Android targets ARM64 only. The earlier ARM64 build reached the original map on an API 37 emulator using translation and ANGLE. A touch-driven victory against Mandragora, private backup and restart retained 17/24, 12 gems and one charge. The user also reported success. Device-specific details remain open.
* The Android emulator's default GLES1 driver crashed in framebuffer deletion. Follow [Android setup](ANDROID.md) for the tested driver configuration. The runtime closes when the app becomes inactive. Reload from the original save slot.
* The shared touchHLE patch and Android-only patch are separate. Check them against the pinned upstream index before updating. Keep the local Android signing key for app upgrades. Keep IPA files, builds, keys, logs, saves and captures out of Git.

## Integration checks

The Windows 1.0.0 suite passed both CTest targets (including eight project tests) and 31 Rust tests. Three isolated launches reached the guest save-slot resource, registered audio peaks of 25235, 0 and 22089 and exited cleanly. The Android 1.0.0 ARM64 package passed the Java input and snapshot tests, v2/v3 signature checks and ELF audit. The legacy emulator build argument is rejected. Physical testing of this APK remains open. See [Windows build instructions](BUILD_WINDOWS.md) and [Android installation and testing](ANDROID.md).

Run the following from the repository root. The smoke test needs an authorized IPA and runs in a disposable copy. The final audit requires only the ARM64 package.

```bat
test.bat
.local\python\python.exe -I tools\validation\smoke.py --ipa game-input\SwordAndPoker2.ipa
build-android.bat
.local\python\python.exe -I tools\validation\android.py
```

## RecompLauncher follow-up

The repository became public during this session. The existing GitHub release `android-v1.0.0` carries both original packages. Its Windows ZIP predates the new profile. No release, catalog submission, pull request or push was made. Keep dist ignored and use only clean packages. The live Windows installation contains private state.

The [profile](../recomplauncher.json) uses the existing read-only IPA argument. The Windows host and a separate MPL-2.0 touchHLE patch honor RECOMPLAUNCHER_DATA. The guest still reads the IPA directly. No setup step, self-updater or automatic save migration is needed. The catalog had no repository match, so the badge points to the homepage.

Repeat the commands above plus `test.bat Debug` and the [schema check](BUILD_WINDOWS.md#recomplauncher-validation). The local smoke input was `sw2.ipa`. See [progress](PROGRESS.md) for results. RecompLauncher 0.95 Beta 2 on this PC did not show Settings → Developers. The smoke test exercises the profile contract independently. The launcher's file picker, backup and restore, and catalog installation remain unverified. No cloud data was sent.

Android code 3 supports opt-in release signing. The local APK is development-signed. An isolated disposable signing test verified the release path. Do not distribute test packages. Preserve the existing key and plan for signature continuity before moving players to a production key.

## Windows v1.1.0

The Windows-only release uses the [v1.1.0 tag](https://github.com/rcerrejon/SwordAndPoker2Recomp/releases/tag/v1.1.0), portable x64 ZIP and SHA-256 sidecar. Android stays on the earlier release. See [source and relinking instructions](WINDOWS_SOURCE.md) and [validation evidence](PROGRESS.md#windows-v110-release-validation). The verification run used `SDL_MOUSE_AUTO_CAPTURE=0` and positioned the QA window at (48, 64) before tapping to avoid interference from the physical cursor. The shipped executable uses normal SDL defaults.

## Next checks

1. With Developer tools available, add a clean extraction of the new Windows ZIP, inspect the Developer tab, pick the authorized IPA, change volume, play and verify the save and log buttons. Use an isolated test profile and keep private saves offline. Check whether the installed client accepts the IPA extension.
2. On a physical ARM64 device, record the Android version, GPU driver, touch behavior, audible music and effects, background transitions and private save recovery.
3. On Windows, use an isolated QA installation to test longer play, memory growth and audio loops past B02F. The prior combat session meter peaked above unity. Listen for distortion.
4. Review corresponding-source and dependency obligations in [Licensing](LICENSING.md) before publishing binary builds. Follow [Android signing](ANDROID.md#recomplauncher-releases) and audit with `.local\python\python.exe -I tools\validation\android.py --release`.
