"""Compile tracked Python source strings without importing or running them."""

from __future__ import annotations

import subprocess
import sys
import tokenize
from pathlib import Path
from typing import Iterable


def check_sources(root: Path, paths: Iterable[str]) -> tuple[int, list[str]]:
    checked, diagnostics = 0, []
    for name in paths:
        if not name.endswith(".py"):
            continue
        checked += 1
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            diagnostics.append(f"{name}: skipped unsafe source path")
            continue
        try:
            with tokenize.open(path) as source:
                compile(source.read(), name, "exec", dont_inherit=True)
        except SyntaxError as err:
            # Don't print source lines: old diagnostic scripts may contain credentials.
            diagnostics.append(f"{name}:{err.lineno}: {err.msg}")
        except (OSError, UnicodeError) as err:
            diagnostics.append(f"{name}: {type(err).__name__}")
    return checked, diagnostics


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.py"], cwd=root, check=True, stdout=subprocess.PIPE
    )
    paths = result.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    checked, diagnostics = check_sources(root, paths)
    for message in diagnostics:
        print(message, file=sys.stderr)
    print(f"{checked} tracked Python files checked; {len(diagnostics)} issue(s)")
    return int(bool(diagnostics))


if __name__ == "__main__":
    raise SystemExit(main())
