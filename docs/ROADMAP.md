# Windows roadmap

The MVP gate is a real playable session, repeated startup, audio output, save/restore and a portable distribution without game files. See PROGRESS.md for the evidence and criteria.

1. Extend the verified Mystic Forest B01F clear, B02F reload and independent slot B check with later-floor mechanics on the QA copy.
2. Measure a longer play session for audio buffer continuity and memory growth. Check different device sample rates and listen for artifacts.
3. Check mixed-DPI displays, alternate GPU drivers and a fresh Windows 11 PC without development tools. Compare with original hardware when available.
4. Split general fixes into independently testable upstream proposals. Review full corresponding-source and dependency obligations before any publication. Do not send patches or binaries without authorization.

## Android follow-up

The first Android ARM64 and x86_64 builds have emulator evidence. Test the ARM64 APK on a physical phone using the default graphics driver. Verify audible music and effects, actual finger drags, background transitions and private save recovery. Investigate the emulator GLES1 crash separately. Linux and WebAssembly remain deferred.
