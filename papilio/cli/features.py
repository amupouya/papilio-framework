from collections.abc import Mapping
from contextlib import suppress
from keyword import iskeyword
from pathlib import Path
from re import fullmatch


def app_names(name: str) -> tuple[str, str]:
    slug = name.replace("_", "-")
    module = slug.replace("-", "_")
    if (
        fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", slug) is None
        or iskeyword(module)
        or module == "run"
    ):
        raise ValueError(f"{name!r} is not available as an app name.")
    return slug, module


def _make_parents(directory: Path, created: list[Path]) -> None:
    missing: list[Path] = []
    while not directory.exists():
        missing.append(directory)
        directory = directory.parent
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Expected a regular directory: {directory}")
    for parent in reversed(missing):
        parent.mkdir()
        created.append(parent)


def write_new_files(changes: Mapping[Path, str], *, new_root: Path | None = None) -> None:
    """Create files exclusively and roll back only paths this invocation created."""
    created: list[Path] = []
    directories: list[Path] = []
    try:
        if new_root is not None:
            _make_parents(new_root.parent, directories)
            new_root.mkdir()
            directories.append(new_root)
        for path, text in changes.items():
            _make_parents(path.parent, directories)
            with path.open("x", encoding="utf-8", newline="") as file:
                created.append(path)
                file.write(text)
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        for directory in reversed(directories):
            # Leave directories containing another writer's files alone.
            with suppress(OSError):
                directory.rmdir()
        raise
