#!/usr/bin/env python3
"""Print sizes of all folders in a specified directory.

Usage:
    python dir_sizes.py [path] [--human] [--sort=size|name] [--max-depth=N]

If path is omitted, uses the current directory.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, Tuple


def get_dir_size(path: Path) -> int:
    """Return total size of files under path (recursively) in bytes."""
    total = 0
    try:
        for entry in path.rglob('*'):
            try:
                if entry.is_file() and not entry.is_symlink():
                    total += entry.stat().st_size
            except (OSError, PermissionError):
                # skip unreadable files
                continue
    except (OSError, PermissionError):
        return 0
    return total


def human_readable(num: int) -> str:
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if num < 1024.0:
            return f"{num:.2f} {unit}"
        num /= 1024.0
    return f"{num:.2f} PB"


def list_folder_sizes(root: Path, max_depth: int | None = None) -> Dict[Path, int]:
    """Return a mapping of immediate subfolders (and optionally nested) to sizes in bytes.

    If max_depth is None, will compute sizes for all directories under root.
    If max_depth==0, only root is considered.
    """
    sizes: Dict[Path, int] = {}

    # Walk directories
    try:
        for dirpath, dirnames, filenames in os.walk(root):
            current = Path(dirpath)
            depth = len(current.relative_to(root).parts)
            if max_depth is not None and depth > max_depth:
                # skip deeper traversal
                dirnames[:] = []
                continue

            # compute size of this directory (files directly under it + nested)
            try:
                sizes[current] = get_dir_size(current)
            except Exception:
                sizes[current] = 0
    except Exception:
        pass

    return sizes


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="List sizes of folders under a path")
    p.add_argument('path', nargs='?', default='.', help='Directory path to analyze')
    p.add_argument('--human', action='store_true', help='Show sizes in human readable form')
    p.add_argument('--sort', choices=['size', 'name'], default='size', help='Sort output by')
    p.add_argument('--max-depth', type=int, default=None, help='Max depth to display (0 = only root)')
    p.add_argument('--min-size', type=int, default=0, help='Minimum size in bytes to show')
    return p.parse_args()


def main(argv: list[str] | None = None) -> int:
    args = parse_args() if argv is None else parse_args_from(argv)
    root = Path(args.path).resolve()

    if not root.exists():
        print(f"Path does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Path is not a directory: {root}")
        return 2

    sizes = list_folder_sizes(root, max_depth=args.max_depth)

    # Filter and sort
    items = [(p, s) for p, s in sizes.items() if s >= args.min_size]
    if args.sort == 'size':
        items.sort(key=lambda x: x[1], reverse=True)
    else:
        items.sort(key=lambda x: str(x[0]))

    for p, s in items:
        display = human_readable(s) if args.human else str(s)
        print(f"{display}\t{p}")

    return 0


def parse_args_from(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="List sizes of folders under a path")
    parser.add_argument('path', nargs='?', default='.', help='Directory path to analyze')
    parser.add_argument('--human', action='store_true', help='Show sizes in human readable form')
    parser.add_argument('--sort', choices=['size', 'name'], default='size', help='Sort output by')
    parser.add_argument('--max-depth', type=int, default=None, help='Max depth to display (0 = only root)')
    parser.add_argument('--min-size', type=int, default=0, help='Minimum size in bytes to show')
    return parser.parse_args(argv)


if __name__ == '__main__':
    raise SystemExit(main())
