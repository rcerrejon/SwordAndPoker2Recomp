# Compatibility record · 2026-12-18

## Tested material

Sword.Poker2 v1.0, bundle jp.gaiagames.SwordAndPoker2WW, executable SwordAndPoker2WW, iPhone OS 3.0 minimum, ARMv6 little-endian 32-bit. IPA SHA-256 41eafd5161c26ba610500087ca63feceffa23ea5bba5c7085ca2e2494cf0df7a. Executable SHA-256 e728a13884d626dd58063738290f1379072bdf8db0b09d876d485f6c3681e461. Top-level application cryptid 0. No encryption bypass. The nested Payload/Payload application is outside the selected root. There are 24,088 symbols, including 18,401 STABS entries. No explicit orientation declaration was found. Observed portrait 320 × 480. The English localization directory exists.

The complete IPA identified above measures 117316145 bytes. Its CRC32 is `30abc026`, measured over the archive with Python's `zlib.crc32`. RecompLauncher uses this pair to recognize the tested copy. Windows still checks the bundle, CPU and encryption on every launch.

## Observations

| Area | Evidence on this Windows machine |
|---|---|
| Boot | Guest ARMv6, libgcc and libstdc++ loaded. UIKit nib and OpenGL ES 1.1 via desktop OpenGL 4.6 on RTX 4090 |
| Menu | Original title artwork, Game Start, Multi Player and About rendered. Game Start led to three save slots and the introduction |
| Interaction | Automated Win32 mouse events clicked, dragged and released cards. One Pair and Two Pair registered. Input at (381,298) mapped to (159,242) after resize. A click in the black bar was ignored |
| Gameplay | Cleared Mystic Forest B01F across sessions. Defeated two Mandragoras and Mushroom Fencer. Used a charge at 16/24 to restore full health. Flush and Two Pair registered. Completed the stairs tutorial and received the 100-gem bonus |
| Persistence | Slot A restored at 19/24 and 12 gems in an unpacked build. After clearing the floor and restarting, B02F showed 24/24, 141 gems and two charges. The floor picker marked B01F complete |
| Audio | MP3 queue submission and IMA4 decoding logged. Nonzero wave samples, mute peak zero and nonzero Windows session peak observed. Human listening and timing fidelity remain unverified |
| Window | Resize, preserved aspect, Alt+Enter in and out, Escape and clean exit observed. Around 30 FPS in sampled title and gameplay intervals |
| Limits | Visual inspection was of guest viewport readbacks. No pixel comparison against original hardware. Campaign completion, multiplayer and other versions were not tested |

## First floor regression

The test installation used a copy of the QA sandbox after the first encounter. No personal save was used. The remainder of B01F took about 286 seconds including time waiting for input. The debug log recorded 277 FPS samples with a median of 30.0 and a minimum of 26.2. Both the floor run and the subsequent reload ended with exit code zero. The B02F viewport PNGs before and after the restart had identical SHA-256 values of `835f0fdfbc8926c67cdf29fa435c79b86a0155527e2b7bb504d71e8de8365771`. These captures are private test artifacts.

The Windows audio session meter observed peaks of 0.99 and 1.04249 in separate runs. The latter warrants checking headroom and listening for distortion. A meter reading alone cannot establish audible fidelity.

## Compatibility changes

The patch in patches/touchhle.patch targets touchHLE v0.3.0. It is separate from the MIT host. It does not patch the guest.

* GLES1-on-GL2 accepts disabling an already inactive GL_POINT_SIZE_ARRAY_OES. The stock assertion was reached with R0 0x8b9c. Enabling this extension remains unsupported.
* The original guest checks its AudioFile format. A premature conversion to linear PCM caused a null write at 0x7ce54 in SoundSystemImp. The runtime now indexes original MP3 and CAF IMA4 packets alongside Symphonia PCM. AudioFile reports compressed descriptions, byte counts and packet ranges. Queue-owned MP3 buffers are matched against the original bytes and receive the corresponding decoded samples with continuous decoder history. IMA4 uses the existing queue decoder. This path is scoped to the observed stereo MP3 and Apple IMA4 streams. Arbitrary external MP3 buffers and general VBR editing are unsupported.
* CFRunLoopRun delegates to the existing thread run loop. CFRunLoopStop marks its innermost active invocation. This allows the guest audio thread to process callbacks.
* Shared immutable UIFont instances remain owned across autorelease pool drains. The previous failure during sizeWithFont: found a string at the released font address.
* SDL provides touch translation. The patch adds resizable windows, aspect fit, bar rejection for initial clicks, optional integer scaling, fullscreen switching, Escape, per-monitor DPI awareness request, swap interval, EAGL filtering and opt-in QA readback. OpenAL listener gain is process-local.

The save directory is runtime/touchHLE_sandbox/jp.gaiagames.SwordAndPoker2WW/Documents. The observed game_data.bin was 512,016 bytes. Close the game before backing up the whole per-bundle directory. Never include it in a release.
