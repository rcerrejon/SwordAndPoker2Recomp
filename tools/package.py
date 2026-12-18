"""Package only manifest-listed components, even after local play."""
from pathlib import Path
import hashlib
import zipfile

root = Path(__file__).resolve().parents[1]
dist = root/"dist/windows-x64"
manifest = (root/"build/Release/install_manifest.txt").read_text(encoding="utf8").splitlines()
files = [Path(p).resolve() for p in manifest] + [dist/"runtime/THIRD-PARTY.txt"]
archive = dist.parent/"SwordAndPokerRecomp-windows-x64.zip"
tmp = archive.with_suffix(".tmp")
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for source in sorted(files):
        name = source.relative_to(dist)
        if name.parts[0] not in {"python", "tools", "runtime", "patches", "docs",
                                 "README.md", "LICENSE", "SwordAndPokerRecomp.exe", "recomplauncher.json"}:
            raise ValueError(f"Unknown distribution path {name}")
        if (source.suffix.lower() in {".ipa", ".log", ".bin", ".png", ".wav", ".plist", ".rgba"}
                or any(p in name.parts for p in ("touchHLE_sandbox", "touchHLE_apps", "Payload"))):
            raise ValueError(f"Unexpected data {name}")
        z.write(source, name)
with zipfile.ZipFile(tmp) as z:
    if z.testzip() or len(set(z.namelist())) != len(files):
        raise ValueError("Invalid archive")
    if ("SwordAndPokerRecomp.exe" not in z.namelist()
            or z.read("recomplauncher.json") != (root/"recomplauncher.json").read_bytes()):
        raise ValueError("The release needs the current RecompLauncher profile beside the executable")
tmp.replace(archive)
with archive.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
print(f"{archive.name}  {len(files)} files  {digest}")
