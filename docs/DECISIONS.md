# Decisions · 2026-12-18

1. Keep the Git working directory name and the existing MIT license. Name the executable SwordAndPokerRecomp. Preserve sw2.ipa in place and use it as a fallback for run.bat.
2. Adopt an external patched HLE runtime. The real executable reached ARM startup before a specific host-side failure. A static recompilation would need a separate Objective-C, UIKit and audio implementation. No UMK3 or Glassline code was imported.
3. Patch only the runtime. In particular, preserve the actual compressed audio format and packet data instead of changing the guest validation result. The application remains read-only.
4. Use CPython embedded for the ZIP, plist and bounded Mach-O inspector. Keep the CLI and selector native C++20. Use a simple Win32 selector only after the runtime demonstrated the original menu.
5. Keep embedded resources, host settings, guest sandbox and diagnostics separate. The supplied archive has nested Payload content. Match touchHLE's top-level application selection, reject conflicting roots, and ignore the nested archive tree for execution.
6. Measure digital output independently of listening quality. Distinguish menu smoke tests, a completed battle, and whole-campaign coverage. Require explicit evidence for each.
