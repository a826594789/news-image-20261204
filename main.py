#!/usr/bin/env python3
"""Copy entry.png from this script's directory to the output directory.

Output directory resolution, in order:
  1. first command-line argument, if given
  2. MAKEFUN_OUTPUT_DIR environment variable, if set
  3. /output, if that directory exists
  4. relative path "out"

The copy is verified with SHA-256 and the destination is chmodded 0644.
Standard library only; no network, no randomness, no timestamps.
"""

import hashlib
import os
import shutil
import sys

SOURCE_NAME = "entry.png"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_output_dir(argv):
    if len(argv) > 1 and argv[1]:
        return argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    return "out"


def main(argv):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, SOURCE_NAME)
    if not os.path.isfile(source):
        print(
            "error: source file %s not found; entry.png must sit in the "
            "same directory as main.py (%s)" % (source, script_dir),
            file=sys.stderr,
        )
        return 1

    output_dir = resolve_output_dir(argv)
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, SOURCE_NAME)

    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)

    source_hash = sha256_of(source)
    dest_hash = sha256_of(destination)
    if source_hash != dest_hash:
        print(
            "error: SHA-256 mismatch after copy: source %s != destination %s"
            % (source_hash, dest_hash),
            file=sys.stderr,
        )
        return 1

    print("copied %s -> %s (sha256=%s)" % (source, destination, source_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
