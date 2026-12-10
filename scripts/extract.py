#!/usr/bin/env python3
"""Copy classified tools and bundled examples out of STM32CubeIDE."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from cubeide import (
    MANIFESTS,
    REPO_ROOT,
    copy_tree,
    cubeide_root,
    example_bucket,
    is_license_file,
    match_component,
    plugin_dirs,
    sha256_file,
    write_origin,
)


def collect_examples(root: Path) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    for dirpath, dirnames, _filenames in os.walk(root):
        dirnames.sort()
        current = Path(dirpath)
        if current.name not in {"Examples", "Applications"}:
            continue
        for child in sorted(path for path in current.iterdir() if path.is_dir()):
            for project in sorted(child.rglob("*")):
                if not project.is_dir():
                    continue
                marker = (project / "Src").is_dir() or (project / "src").is_dir() or any(project.glob("*.ioc"))
                if not marker:
                    continue
                bucket = example_bucket(project.relative_to(root))
                if bucket is None:
                    continue
                found.append((project, bucket))
    return found


def extract(dry_run: bool) -> None:
    root = cubeide_root()
    file_rows = ["source_path\tdestination_path\tsha256\tcomponent"]
    license_rows = ["component\tlicense_path\tsource_path\tverified"]
    for plugin in plugin_dirs(root):
        matched = match_component(plugin.name)
        if matched is None:
            continue
        destination_rel, component = matched
        source_tools = plugin / "tools"
        if not source_tools.is_dir():
            raise SystemExit(f"{plugin} has no tools directory")
        destination = REPO_ROOT / destination_rel
        license_names: list[str] = []
        for candidate in sorted(plugin.iterdir()):
            if candidate.is_file() and is_license_file(candidate):
                license_names.append(candidate.name)
        print(f"{component}: {source_tools} -> {destination}")
        if dry_run:
            continue
        copied = copy_tree(source_tools, destination)
        for name in license_names:
            target = destination / name
            source = plugin / name
            target.write_bytes(source.read_bytes())
            license_rows.append(
                f"{component}\t{target.relative_to(REPO_ROOT).as_posix()}\t"
                f"{source.relative_to(root).as_posix()}\tno"
            )
        write_origin(destination, component, source_tools, license_names)
        for path in sorted(source_tools.rglob("*")):
            if not path.is_file() or path.is_symlink():
                continue
            relative = path.relative_to(source_tools)
            file_rows.append(
                f"{path.relative_to(root).as_posix()}\t"
                f"{(destination / relative).relative_to(REPO_ROOT).as_posix()}\t"
                f"{sha256_file(path)}\t{component}"
            )
        print(f"  copied {copied} files")
    examples = collect_examples(root)
    for project, bucket in examples:
        destination = REPO_ROOT / "examples" / bucket / project.name
        print(f"example {bucket}: {project} -> {destination}")
        if dry_run:
            continue
        copy_tree(project, destination)
    if not examples:
        print("example projects: 0")
    if dry_run:
        return
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / "files.tsv").write_text("\n".join(file_rows) + "\n", encoding="utf-8")
    (MANIFESTS / "licenses.tsv").write_text(
        "\n".join(license_rows) + "\n",
        encoding="utf-8",
    )
    checksums = ["# sha256  relative-to-repo"]
    for row in file_rows[1:]:
        _source, dest, digest, _component = row.split("\t")
        checksums.append(f"{digest}  {dest}")
    (MANIFESTS / "checksums.sha256").write_text(
        "\n".join(checksums) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    extract(args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
