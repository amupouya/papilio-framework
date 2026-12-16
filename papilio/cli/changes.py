from collections.abc import Mapping
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory


def apply_changes(root: Path, changes: Mapping[Path, str]) -> None:
    """Stage complete files before replacing any target and undo a failed batch."""
    with TemporaryDirectory(prefix=".papilio-add-", dir=root) as directory:
        stage = Path(directory)
        originals = _stage_files(root, stage, changes)
        created: list[Path] = []
        written: list[Path] = []
        try:
            for path in changes:
                relative = path.relative_to(root)
                target = stage / "new" / relative
                missing: list[Path] = []
                parent = path.parent
                while not parent.exists():
                    missing.append(parent)
                    parent = parent.parent
                for directory in reversed(missing):
                    directory.mkdir()
                    created.append(directory)
                target.replace(path)
                written.append(path)
        except OSError:
            for path in reversed(written):
                backup = originals[path]
                if backup is None:
                    path.unlink(missing_ok=True)
                else:
                    backup.replace(path)
            for directory in reversed(created):
                directory.rmdir()
            raise


def _stage_files(root: Path, stage: Path, changes: Mapping[Path, str]) -> dict[Path, Path | None]:
    resolved_root = root.resolve()
    originals: dict[Path, Path | None] = {}
    for path, text in changes.items():
        relative = path.relative_to(root)
        if path.is_symlink() or path.resolve() != resolved_root / relative:
            raise ValueError(f"Expected a regular project path: {relative}.")
        target = stage / "new" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        original = None
        if path.exists():
            if not path.stat().st_mode & 0o222:
                raise PermissionError(f"Read-only project file: {relative}.")
            original = stage / "old" / relative
            original.parent.mkdir(parents=True, exist_ok=True)
            copy2(path, original)
            copy2(path, target)
        target.write_text(text, encoding="utf-8")
        originals[path] = original

    return originals
