#!/usr/bin/env python3
"""Entry point for make.fun news-image-20261126 (account b113).

The image is rendered at build time by gen.py (PIL) and committed to
this repository as entry.png. This program is intentionally tiny and
uses only the Python standard library: the grader runs it with no
third-party packages installed, so it must not import PIL, numpy or
anything beyond the standard library.

All it does is copy entry.png from the repository into the output
directory the grader provides via MAKEFUN_OUTPUT_DIR (default "out"),
then verify the copy byte for byte. Exit code 0 on success, 1 on
any failure (missing source, copy error, or sha mismatch).
"""
import hashlib
import os
import shutil
import sys


def sha256_of(path):
    """Return the hex sha256 digest of a file, read in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    destination = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, destination)

    source_sha = sha256_of(source)
    dest_sha = sha256_of(destination)
    if source_sha != dest_sha:
        print("copy mismatch: %s != %s" % (source_sha, dest_sha),
              file=sys.stderr)
        return 1

    size = os.path.getsize(destination)
    print("OK entry.png %d bytes sha256=%s" % (size, dest_sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
