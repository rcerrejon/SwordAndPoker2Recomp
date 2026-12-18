"""Build the ARM64 APK with the installed Android SDK and pinned runtime."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

root = Path(__file__).resolve().parents[1]
local = root / ".local"
source = local / "research/touchHLE"
sdk = Path(os.environ["ANDROID_HOME"])
ndk = Path(os.environ["ANDROID_NDK_HOME"])
bin_dir = ndk / "toolchains/llvm/prebuilt/windows-x86_64/bin"
tools = sdk / "build-tools/35.0.0"
platform = sdk / "platforms/android-35/android.jar"
abi = "arm64-v8a"
native = local / "and/aarch64-linux-android/release"
credentials = ("SAP_ANDROID_KEYSTORE", "SAP_ANDROID_ALIAS", "SAP_ANDROID_STORE_PASS", "SAP_ANDROID_KEY_PASS")
release = any(name in os.environ for name in credentials)
if release and not all(os.environ.get(name) for name in credentials):
    raise SystemExit("Incomplete Android signing configuration. See docs/ANDROID.md")
debug_key = local / "android-debug.jks"
key = Path(os.environ["SAP_ANDROID_KEYSTORE"]) if release else debug_key
if release and (not key.is_file() or (debug_key.exists() and key.samefile(debug_key))):
    raise SystemExit("Select an existing release keystore")
suffix = "android-arm64" if release else abi
dest = root / "dist/android" / f"SwordAndPokerRecomp-{suffix}.apk"
dest.parent.mkdir(exist_ok=True, parents=True)


def run(*args):
    subprocess.run(args, check=True)


def assets(apk):
    # Only use support files from the pinned runtime source tree.
    for folder in ("touchHLE_fonts", "touchHLE_dylibs"):
        for path in sorted((source / folder).iterdir()):
            if path.suffix in (".otf", ".ttf", ".dylib", ".md") or path.name.startswith(("LICENSE.", "COPYING.")):
                apk.write(path, f"assets/{folder}/{path.name}")
    apk.write(source / "touchHLE_default_options.txt", "assets/touchHLE_default_options.txt")
    notices = [root / "LICENSE", source / "LICENSE", local / "backend/COPYING.txt",
               source / "vendor/SDL/LICENSE.txt", source / "vendor/openal-soft/COPYING",
               source / "vendor/boost/LICENSE_1_0.txt"]
    notices.extend(sorted((native / "build").glob("touchHLE-*/out/*_license.txt")))
    notices.extend(sorted((native / "build").glob("touchHLE-*/out/rust_dependencies.txt")))
    notices.extend(sorted((source / "touchHLE_fonts").glob("LICENSE.*")))
    notices.extend(sorted((source / "touchHLE_dylibs").glob("COPYING.*")))
    notices.append(source / "touchHLE_dylibs/README.md")
    text = ("SwordAndPokerRecomp for Android\nModified touchHLE v0.3.0 "
            "© 2023–2026 touchHLE project contributors. GPL-3.0-or-later.\n"
            "Runtime changes under MPL-2.0. SDL2 uses a compatibility shim for Android looper polling.\n")
    for path in notices:
        text += "\n\n" + path.name + "\n\n" + path.read_text(encoding="utf-8", errors="replace")
    apk.writestr("assets/NOTICES.txt", text)
    for name in ("NOTICE", "NOTICE.toolchain"):
        apk.write(ndk / name, "assets/ndk/" + name)


with tempfile.TemporaryDirectory(dir=local) as tmp:
    work = Path(tmp)
    classes = work / "classes"
    classes.mkdir()
    java = list((root / "android/src").glob("*.java"))
    java += list((source / "vendor/SDL/android-project/app/src/main/java").rglob("*.java"))
    run("javac", "-encoding", "UTF-8", "-source", "8", "-target", "8", "-bootclasspath",
        os.pathsep.join(map(str, (tools / "core-lambda-stubs.jar", platform))), "-d", classes, *java)
    run("jar", "cf", work / "app.jar", "-C", classes, ".")
    tests = work / "tests"
    tests.mkdir()
    run("javac", "-cp", classes, "-d", tests, root / "tests/AndroidImportTest.java")
    sandbox = work / "test-input"
    sandbox.mkdir()
    run("java", "-cp", os.pathsep.join(map(str, (classes, tests))),
        "org.swordandpoker.recomp.AndroidImportTest", sandbox)
    run("java", "-cp", tools / "lib/d8.jar", "com.android.tools.r8.D8", "--min-api", "24",
        "--lib", platform, "--output", work, work / "app.jar")
    unsigned = work / "unsigned.apk"
    run(tools / "aapt2.exe", "link", "-I", platform, "--manifest", root / "android/AndroidManifest.xml",
        "-o", unsigned)
    with zipfile.ZipFile(unsigned, "a", compression=zipfile.ZIP_DEFLATED) as apk:
        apk.write(work / "classes.dex", "classes.dex")
        assets(apk)
        for src in (native / "libSDL2.so", native / "libtouchHLE.so",
                    Path(os.environ["CARGO_NDK_SYSROOT_LIBS_PATH"]) / "libc++_shared.so"):
            run(bin_dir / "llvm-strip.exe", "--strip-unneeded", "-o", work / src.name, src)
            apk.write(work / src.name, "lib/" + abi + "/" + src.name)
    aligned = work / "aligned.apk"
    run(tools / "zipalign.exe", "-f", "4", unsigned, aligned)
    if not release and not key.exists():
        run("keytool", "-genkeypair", "-keystore", key, "-storepass", "android",
            "-keypass", "android", "-alias", "androiddebugkey", "-keyalg", "RSA", "-keysize", "2048",
            "-validity", "10000", "-dname", "CN=Android Debug,O=Android,C=US")
    signer = ("java", "-jar", tools / "lib/apksigner.jar")
    signed = work / "signed.apk"
    options = ["--ks-key-alias", os.environ["SAP_ANDROID_ALIAS"], "--ks-pass", "env:SAP_ANDROID_STORE_PASS",
               "--key-pass", "env:SAP_ANDROID_KEY_PASS"] if release else ["--ks-pass", "pass:android"]
    run(*signer, "sign", "--ks", key, *options, "--out", signed, aligned)
    verified = subprocess.check_output([*signer, "verify", "--verbose", "--print-certs", signed], text=True)
    if release and "cn=android debug" in verified.lower():
        raise ValueError("Refusing to publish an APK signed with an Android debug certificate")
    print(verified)
    with zipfile.ZipFile(signed) as apk:
        if apk.testzip() or any(n.lower().endswith((".ipa", ".log", ".bin", ".png")) for n in apk.namelist()):
            raise ValueError("Invalid APK payload")
    signed.replace(dest)
digest = hashlib.sha256(dest.read_bytes()).hexdigest()
dest.with_suffix(".apk.sha256").write_text(f"{digest}  {dest.name}\n", encoding="ascii")
print(dest, digest)
