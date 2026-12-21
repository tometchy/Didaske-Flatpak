#!/usr/bin/env python3
"""Extract a verified Didaske Flatpak release without links or unsafe paths."""
import argparse
from pathlib import Path, PurePosixPath
import re
import tarfile

BUDGET = 950_000_000
REQUIRED = {
    "repo/config", "repo/summary", "repo/summary.sig",
    "public.gpg", "version.txt", "version.txt.asc",
    "didaske.flatpakrepo", "aarch64.commit", "x86_64.commit",
}

def unpack(archive, output, budget=BUDGET):
    if output.exists():
        raise ValueError("Output must not exist")
    with tarfile.open(archive, "r:gz") as tar:
        seen = {}
        total = 0
        for member in tar:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or "\\" in member.name:
                raise ValueError(f"Unsafe archive path: {member.name}")
            name = path.as_posix()
            if name in seen or not (member.isdir() or member.isfile()):
                raise ValueError(f"Invalid archive member: {member.name}")
            if name == "." and not member.isdir():
                raise ValueError("Invalid archive root")
            seen[name] = member
            if member.isfile():
                total += member.size
                if total > budget:
                    raise ValueError("Flatpak Pages budget exceeded")
        if not all(name in seen and seen[name].isfile() for name in REQUIRED):
            raise ValueError("Missing signed repository metadata")
        for name in seen:
            if name != "." and not name.startswith("repo/") and name != "repo" and name not in REQUIRED:
                raise ValueError(f"Unexpected top-level entry: {name}")
        output.mkdir()
        for name, member in seen.items():
            dest = output / name
            if member.isdir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tar.extractfile(member) as src, dest.open("xb") as dst:
                    while chunk := src.read(1024 * 1024):
                        dst.write(chunk)
        for arch in ("aarch64", "x86_64"):
            if not re.fullmatch(r"[a-f0-9]{64}\n", (output / f"{arch}.commit").read_text()):
                raise ValueError(f"Invalid commit for {arch}")
    print(f"Flatpak Pages: {total} served bytes, {len(seen)} members")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    unpack(args.archive, args.output)
