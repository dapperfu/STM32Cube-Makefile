#!/usr/bin/env python3
"""Classify plugins and bundled example directories."""

from __future__ import annotations

import os
from pathlib import Path

from cubeide import (
    MANIFESTS,
    cubeide_root,
    example_bucket,
    match_component,
    plugin_dirs,
)


def main() -> None:
    root = cubeide_root()
    component_rows = ["component\tsource\tdestination"]
    example_rows = ["source\tbucket"]
    seen_examples: set[Path] = set()
    for plugin in plugin_dirs(root):
        matched = match_component(plugin.name)
        if matched is None:
            continue
        destination, component = matched
        component_rows.append(
            f"{component}\t{plugin.relative_to(root).as_posix()}\t{destination}"
        )
    for dirpath, dirnames, _filenames in os.walk(root):
        dirnames.sort()
        current = Path(dirpath)
        if current.name not in {"Examples", "Applications"}:
            continue
        for child in sorted(current.rglob("*")):
            if not child.is_dir():
                continue
            if child in seen_examples:
                continue
            relative = child.relative_to(root)
            bucket = example_bucket(relative)
            if bucket is None:
                continue
            if (child / "Src").is_dir() or (child / "src").is_dir() or any(child.glob("*.ioc")):
                seen_examples.add(child)
                example_rows.append(f"{relative.as_posix()}\t{bucket}")
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / "components.tsv").write_text(
        "\n".join(component_rows) + "\n",
        encoding="utf-8",
    )
    (MANIFESTS / "examples.tsv").write_text(
        "\n".join(example_rows) + "\n",
        encoding="utf-8",
    )
    print(f"components: {len(component_rows) - 1}")
    print(f"example projects: {len(example_rows) - 1}")


if __name__ == "__main__":
    main()
