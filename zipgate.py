import argparse
import json
import stat
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile

VERSION = "0.1.0"
LIMIT = 64 * 1024 * 1024
EXCLUDED = {".git", ".venv", ".ssh", ".aws", "node_modules", "__pycache__", "browser-profile",
            "profile", "profiles", "sessions", "cookies", "login data"}
KEY_EXTENSIONS = {".pem", ".key", ".p12", ".pfx", ".sqlite", ".har", ".log"}


def check(zip_path):
    errors = []
    names = set()
    file_names = set()
    index = False
    files = 0
    total = 0
    if zip_path.stat().st_size > LIMIT:
        return 0, 0, ["archive exceeds 64 MiB"]
    with ZipFile(zip_path) as archive:
        for entry in archive.infolist():
            name = entry.orig_filename
            parts = name.rstrip("/").split("/")
            display = json.dumps(name[:240])
            if (not name or len(name) > 1024 or not name.isprintable() or "\\" in name or ":" in name
                    or name.startswith("/") or any(x in {"", ".", ".."} for x in parts)):
                errors.append(f"{display}: invalid archive path")
                continue
            key = name.rstrip("/").casefold()
            if key in names:
                errors.append(f"{display}: repeated path")
            names.add(key)
            if stat.S_ISLNK(entry.external_attr >> 16):
                errors.append(f"{display}: symlink")
                continue
            if entry.flag_bits & 1:
                errors.append(f"{display}: encrypted entry")
            lower = [x.casefold() for x in parts]
            if (any(x in EXCLUDED or x == ".env" or x.startswith(".env.") for x in lower)
                    or Path(lower[-1]).suffix in KEY_EXTENSIONS):
                errors.append(f"{display}: not allowed in a static release")
            if entry.is_dir():
                continue
            file_names.add(key)
            files += 1
            total += entry.file_size
            index |= name == "index.html" and entry.file_size > 0
        if len(archive.infolist()) > 5000:
            errors.append("archive exceeds 5000 entries")
    parents = set()
    for path in names:
        while "/" in path:
            path = path.rsplit("/", 1)[0]
            if path in parents:
                break
            parents.add(path)
    if parents & file_names:
        errors.append("a path is used as both a file and a directory")
    if not index:
        errors.append("missing non-empty index.html at archive root")
    if total > LIMIT:
        errors.append("uncompressed files exceed 64 MiB")
    return files, total, errors


def main(argv=None):
    parser = argparse.ArgumentParser(prog="zipgate", description="Check a static site ZIP before publishing.")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args(argv)
    try:
        files, size, errors = check(args.archive)
    except (OSError, BadZipFile, UnicodeError, ValueError):
        print("zipgate: cannot read ZIP metadata", file=sys.stderr)
        return 2
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"{files} files ready, {size} bytes uncompressed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
