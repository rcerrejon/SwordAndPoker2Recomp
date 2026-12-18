"""Audit local Android packages without executing the guest."""
import hashlib
import json
from pathlib import Path
import struct
import zipfile


def check_elf(raw, abi):
    if raw[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", raw, 18)[0] != abi:
        raise ValueError("Wrong ELF class or architecture")
    offset = struct.unpack_from("<Q", raw, 32)[0]
    size, count = struct.unpack_from("<HH", raw, 54)
    headers = [struct.unpack_from("<II6Q", raw, offset+i*size) for i in range(count)]
    segments = [h for h in headers if h[0] == 1]
    if not segments or any(h[-1] < 16384 or (h[2] - h[3]) % 16384 for h in segments):
        raise ValueError("Expected 16 KiB ELF load segment alignment")


def audit(path, abi, machine):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != path.with_suffix(".apk.sha256").read_text().split()[0]:
        raise ValueError("APK checksum mismatch")
    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        if apk.testzip() or len(set(names)) != len(names):
            raise ValueError("Corrupt or ambiguous archive")
        if any(n.lower().endswith((".ipa", ".log", ".bin", ".jks", ".snapshot", ".png", ".wav"))
               or "touchHLE_sandbox" in n for n in names):
            raise ValueError("Unexpected APK content")
        libs = {n for n in names if n.startswith("lib/")}
        if libs != {f"lib/{abi}/{name}" for name in ("libtouchHLE.so", "libc++_shared.so", "libSDL2.so")}:
            raise ValueError("Unexpected native library set")
        for name in libs:
            check_elf(apk.read(name), machine)
        for name in ("AndroidManifest.xml", "assets/NOTICES.txt", "classes.dex"):
            if not apk.getinfo(name).file_size:
                raise ValueError("Empty file " + name)
    return dict(sha256=digest, files=len(names), libraries=sorted(libs), elf_16k=True)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    results = {abi: audit(root / f"dist/android/SwordAndPokerRecomp-{abi}.apk", abi, machine)
               for abi, machine in (("arm64-v8a", 183), ("x86_64", 62))}
    (root / "reports").mkdir(exist_ok=True)
    (root / "reports/android-validation.json").write_text(json.dumps(results, indent=2))
    print(results)
