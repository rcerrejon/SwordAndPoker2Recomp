# Checkpoint · 2026-12-18 · Windows x64

Start with AGENTS.md, docs/PROGRESS.md, this file and git status --short --branch. The user wants Spanish communication, English project files and an early checkpoint if approaching the five-hour usage limit. Quota percentage was unavailable. This checkpoint was created proactively.

## Verified baseline

The original local sw2.ipa remains untracked at repo root. SHA-256 41eafd5161c26ba610500087ca63feceffa23ea5bba5c7085ca2e2494cf0df7a before and after. No extracted game material belongs in source control or distribution. Do not fetch an IPA. Use the root-level application inside the ZIP. A second nested copy is ignored.

A C++20 Windows host, embedded Python inspector and locally patched touchHLE v0.3.0 execute the guest. Keep the 11-file MPL patch in patches/touchhle.patch. The actual checkout and caches under .local are disposable except for local test evidence. Stock v0.3.0 hits a GLES assertion. Next failures were a compressed audio format mismatch at 0x7ce54, missing CFRunLoopRun and a stale UIFont. The patch addresses these without changing guest instructions. Details in COMPATIBILITY.md.

A real run reached the title, menu, slot A, world map and Mystic Forest. Win32 mouse messages drove two rounds against Mandragora ending in You Win. Slot A restored the cleared encounter, 19/24 and 12 gems in a fresh process, also from the unpacked portable build. OpenAL wave captures showed nonzero music and digital silence when muted. A separate WASAPI session meter measured peak 0.99 for the unpacked backend. No listening test. Debug and Release host tests and Rust viewport tests passed. Three isolated title/menu starts exited normally. See reports/smoke.json, reports/audio-meter.txt, .local/victory.log, .local/hostgame.log, .local/victory.png, .local/clear.png and .local/zip-restore.png on this machine only.

## First floor and release checkpoint

The last verified scope is M12 through the first floor and repeated startup. A separate .local/session copy of the portable package was seeded once from .local/backend/touchHLE_sandbox (QA progress only). Mouse input drove the second Mandragora victory, a healing charge, the Mushroom Fencer victory and floor bonus. A new process restored slot A on B02F with 141 gems, 24/24 and two charges. The floor picker showed the B01F crown. Both processes exited cleanly. The B02F PNGs matched exactly. See reports/floor-validation.json, .local/floor-complete.log, .local/floor-reload.log and .local/session/next-floor*.png. These local files must stay private.

Two further runs created slot B, entered B01F with zero gems and restarted. The slot screen showed A at 02F, B at 01F and C unused. Loading A reproduced the identical B02F viewport hash and the B01F crown. Both exits were clean. See .local/slot-b.log, .local/slot-a-after-b.log, .local/session/two-slots.png and .local/session/slot-a-after-b.png.

The final ZIP SHA-256 is 3aee77a5479307a4613b3475da39126dade976da1815adf9aeeddf8d4bd18d9a. CRC checks passed for all 85 files. Its host and runtime executables matched the floor test copy byte for byte. The ZIP was retested after documentation and inspection report updates. OpenAL peaks were 25009, 0 and 25235 across three runs. All reached the save-slot resource after mouse input and exited normally. Both host configurations passed CTest and the 31 Rust tests. The combat WASAPI peak of 1.04249 needs a listening check for distortion. No failures remain on the verified route. Long sessions, other builds and other PCs remain open.

The local source checkpoint is dist/SwordAndPokerRecomp-source-checkpoint.zip with its SHA-256 sidecar. It preserves project files and the patch without dependencies or guest material. It is not a complete third-party corresponding-source package. No remote publication was performed.

## Resume

1. Run test.bat and test.bat Debug. Use the normal developer desktop if the sandbox blocks SDK tools. No global installation is needed beyond the documented prerequisites.
2. Run run.bat --ipa sw2.ipa --analyze-only and .local\python\python.exe -I tools\validation\smoke.py --ipa sw2.ipa. The smoke test uses a throwaway install. Its first draft targeted the SDL helper and sampled a black transition. The final test waits for SDL_app and a nonblank frame.
3. Reserve run.bat and dist/windows-x64/SwordAndPokerRecomp.exe for personal play. The live installation has personal progress and settings. Both hashes were unchanged after building and testing. Never copy a test save over user progress. Use the clean ZIP for testing. Do not publish without a corresponding-source distribution review.
4. Run .local\python\python.exe -I tools\validation\session.py --start sw2.ipa to resume the existing isolated test installation. Inspect .local/session/frame.png and follow BUILD_WINDOWS.md for mouse controls. Resume A at B02F and track memory, audio loops and gain across later battles. Exit with .local\python\python.exe -I tools\validation\session.py --quit. Multi Player, campaign completion and a second PC remain untested.
