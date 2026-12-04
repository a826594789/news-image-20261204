#!/usr/bin/env python3
"""Copy the news-image entry (entry.png) into the output directory.

Pure standard library. Usage: python3 main.py [output_dir]
Output directory resolution: argv[1] if given, else $MAKEFUN_OUTPUT_DIR
if set, else "/output" if that directory exists, else "./out". The
"/output" fallback matters because the make.fun grader runs this script
with no arguments from a read-only working directory, so a relative
"out" cannot be created there.

The copy is verified after writing: the SHA-256 of the destination must
match the SHA-256 of the source, and the destination is left readable
(mode 0644) regardless of the caller's umask.
"""
import hashlib
import os
import shutil
import sys

SOURCE = "entry.png"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_output_dir():
    if len(sys.argv) > 1:
        return sys.argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    return "out"


def main():
    out_dir = resolve_output_dir()
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SOURCE)
    if not os.path.isfile(src):
        sys.stderr.write(
            "error: %s not found next to main.py in %s; the entry image "
            "must ship in the same directory as main.py, nothing to copy\n"
            % (SOURCE, here))
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, SOURCE)
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    if src_hash != dst_hash:
        sys.stderr.write(
            "error: sha256 mismatch after copy: %s != %s\n" % (dst_hash, src_hash))
        return 1
    print("copied %s -> %s (sha256 %s)" % (src, dst, dst_hash))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
