#!/usr/bin/env python3
"""Write a file inventory of the unpacked STM32CubeIDE tree."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from cubeide import MANIFESTS, cubeide_root, sha256_file

# Purpose: Hash every upstream file so later extraction can prove it did not modify the IDE.
# Rationale: Checksums are computed from the source tree only, and the walk never opens a file for write.
# Assumptions: CUBEIDE_ROOT points at the unpacked IDE, not at a parent that also holds the .deb copies.
# Constraints: The walk follows directory order and does not follow directory symlinks.


def main() -> None:
    root = cubeide_root()
    rows: list[str] = ["relative_path\tsize\tsha256"]
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        filenames.sort()
        for name in filenames:
            path = Path(dirpath) / name
            if path.is_symlink():
                continue
            relative = path.relative_to(root).as_posix()
            rows.append(f"{relative}\t{path.stat().st_size}\t{sha256_file(path)}")
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / "inventory.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"wrote {len(rows) - 1} files to manifests/inventory.tsv")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
