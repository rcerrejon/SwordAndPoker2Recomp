# Windows architecture

1. A C++20 Windows host owns CLI parsing, settings, process supervision, logs and exit status. Resolve application files from the executable directory and the input from the caller. Use explicit executable paths and Windows argument quoting.
2. Run an isolated standard-library Python inspector. Read the ZIP, root plist, Mach-O commands, hashes and inventory in memory. Report static evidence independently from observed runtime results. Reject invalid or encrypted inputs for execution. Never use a report from an earlier invocation as permission to launch.
3. Spawn a separate, pinned touchHLE build with the absolute original IPA path. Keep runtime resources in its working directory. Keep writes in its per-bundle virtual Documents area, separate from host settings. Allow only trusted authorized inputs. Emulation is not a security sandbox.
4. Keep host compatibility changes as an auditable patch against a pinned upstream revision. SDL and OpenAL stay in the backend, avoiding a second renderer or mixer. No guest injection, reconstructed gameplay or synthetic menu.
5. The release tree is local output. Preserve sources, notices and corresponding build instructions before any external redistribution. Never package user state.
