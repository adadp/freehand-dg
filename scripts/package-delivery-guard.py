"""Produce the fixed five-member Delivery Guard archive and a detached manifest."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

MEMBERS = ("SKILL.md", "delivery-guard.json", "references/checks.md", "references/handoff.md", "references/limits.md")
DEFAULT = Path(__file__).resolve().parents[1] / "overlay/src/freehand/delivery_guard_data/adadp-delivery-guard"


def package(source: Path, out: Path):
    data = {name: (source / name).read_bytes() for name in MEMBERS}
    for value in data.values():
        value.decode("utf-8")
        if b"\r" in value or value.startswith(b"\xef\xbb\xbf") or not value.endswith(b"\n"):
            raise ValueError("Expected UTF-8/LF without BOM")
    version = json.loads(data["delivery-guard.json"])["version"]
    archive = out / f"adadp-Delivery-Guard-{version}-Freehand.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_STORED) as z:
        for name, value in data.items():
            info = zipfile.ZipInfo("adadp-delivery-guard/" + name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system, info.external_attr = 3, 0o100644 << 16
            z.writestr(info, value)
    with zipfile.ZipFile(archive) as z:
        assert z.namelist() == ["adadp-delivery-guard/" + name for name in MEMBERS]
        assert all(z.read("adadp-delivery-guard/" + name) == value for name, value in data.items())
    manifest = dict(version=version, archive=archive.name, archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                    core_bytes=len(data["SKILL.md"]),
                    members={name: hashlib.sha256(value).hexdigest() for name, value in data.items()})
    (out / "Delivery-Guard-Package.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", type=Path, default=DEFAULT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    print(json.dumps(package(args.source, args.out)))
