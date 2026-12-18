# Android compatibility build

## Play on an ARM64 phone

Download the APK from the [Android ARM64 release](https://github.com/rcerrejon/SwordAndPoker2Recomp/releases/tag/android-v1.0.0) or build `dist/android/SwordAndPokerRecomp-arm64-v8a.apk` locally. Android requires a 64-bit ARM device. The manifest requests Android 7.0 (API 24) or newer. The recorded emulator session used API 37.

1. Install the APK and open SwordAndPokerRecomp. Keep the original authorized IPA accessible through the Android file picker.
2. Tap **Select IPA** and select the file. The filename can vary. This build accepts only the exact, unencrypted v1.0 ARMv6 archive documented in [Compatibility](COMPATIBILITY.md). It checks the size and SHA-256 while copying to internal storage, then verifies it again before each launch. A failed import keeps the previous copy. Allow about 120 MB of free space for the copy, plus app storage.
3. Tap **Launch**. Tap through the original title, select **Game Start** and choose a slot. Drag cards with one finger. Wait for in-game saves before leaving.
4. Back returns to the launcher. Backgrounding can end the guest process under touchHLE v0.3.0. Launch and reload from a saved slot. **Last runtime log** shows the last 32 KiB of diagnostics. Keep logs private.
5. With the game closed, use **Save backups** to snapshot all slots together. Restoring requires confirmation and saves the current file first. The snapshots are private to the application. Clearing app storage or uninstalling removes the imported IPA, saves and snapshots. Keep the same signing key and install updates in place.

## Rebuild on Windows

Use the [Windows prerequisites](BUILD_WINDOWS.md) plus Android Studio with its bundled JDK, Android SDK Platform 35, Build Tools 35.0.0, NDK 27.1.12297006 and CMake 3.22.1. The script uses the standard Android Studio installation under Program Files and finds the SDK in ANDROID_HOME or the default LocalAppData location. Build from the repository root.

```bat
build-android.bat
.local\python\python.exe -I tools\validation\android.py
```

The first build downloads pinned dependencies into .local. The application uses SDK command-line packaging, Java, SDL2 and a Rust cdylib. No game files are needed to compile. The Android-only patch selects the verified internal file and private sandbox. It applies on top of the shared touchHLE patch. The nested CMake builds use android/toolchain.cmake to select the ABI explicitly. The SDL include shim adapts the pinned sensor driver's nonblocking poll to NDK 27.

The build runs the synthetic Java tests, compiles the APK and verifies its signature. The final validation command checks the APK against its SHA-256 sidecar, inspects ZIP integrity, checks the ARM64 library set and 16 KiB ELF load segment alignment, and writes reports/android-validation.json. It does not prove execution on 16 KiB hardware.

## RecompLauncher releases

The [Android guide](https://github.com/elripalda/RecompLauncher/blob/main/docs/ANDROID.md) calls for one signed APK, uploaded directly. The Windows ZIP supplies the profile. Android opens the existing MAIN/LAUNCHER activity and uses the system document picker. The APK contains no profile and exposes no private files to other apps.

The published v1.0.0 APK used version code 2 and a development certificate. The next build uses code 3. Raise it for each subsequent release, set the intended version name and keep the package ID. With no signing variables set, local builds still use `.local/android-debug.jks`. Preserve this key privately. Android rejects in-place upgrades signed with a different certificate. Uninstalling erases the app's private saves and backups. Plan migration before switching existing users to a release key.

For distribution, provide a stable private release key. Set all four variables in the build environment through a secret manager. Keep the keystore and passwords out of Git.

* `SAP_ANDROID_KEYSTORE` points to the existing release keystore.
* `SAP_ANDROID_ALIAS` selects its signing entry.
* `SAP_ANDROID_STORE_PASS` and `SAP_ANDROID_KEY_PASS` hold the store and entry passwords.

Run `build-android.bat` and `.local\python\python.exe -I tools\validation\android.py --release`. Check the signer fingerprint against your expected release certificate. Only use `dist/android/SwordAndPokerRecomp-android-arm64.apk` and its matching checksum from a successful release build. Partial settings, a missing keystore or an Android Debug certificate fail packaging. Review [third-party obligations](LICENSING.md) before distributing binaries.

## Observed results and limits

A temporary API 37 Android Virtual Device on Windows ran the ARM64 build through Android's ARM64 translation on an x86_64 host. A physical phone remains unverified.

* The default emulator GLES1 driver crashed in glDeleteFramebuffersOES. The test switched only this package to ANGLE on the disposable emulator following [Android's per-app ANGLE test procedure](https://developer.android.com/games/develop/vulkan/overview). The APK does not modify device driver settings. Try the phone's default driver first.
* With ANGLE over SwiftShader, the ARM64 run loaded the IPA via the system document picker, rendered the original menu, created slot A, entered Mystic Forest and defeated Mandragora. Touch drags produced Two Pair and a finishing Straight. The app saved a 512,016-byte game_data.bin. A restart, APK update and private backup restore retained the cleared node, 17/24, 12 gems and one charge.
* The ARM64 run recorded 396 FPS samples at 540 × 1200 with a 540 × 810 viewport, median 29.99. These figures describe the emulator session only. The runtime submitted MP3 and decoded IMA4 audio. The emulator ran with audio output disabled, so audible playback on Android remains unverified.
* The input policy deliberately rejects repacked archives and other builds, including an IPA with the same executable but different ZIP metadata. Investigate other authorized builds with the desktop inspector before extending the list. No decryption is supported.
* No shared-storage save transfer, network service, cloud backup or synchronization is implemented. Long play, interrupts and real handset drivers still need testing.
