from pathlib import Path

from .features import app_names
from .layouts import Layout
from .project import read_starter


def plan_app(root: Path, name: str) -> dict[Path, str]:
    _, module = app_names(name)
    starter = read_starter(root)
    apps = root / "src" / starter.package / "apps"
    if apps.is_symlink() or not (apps / "__init__.py").is_file():
        raise ValueError(f"App package not found at {apps.relative_to(root)}.")
    layout = starter.layout
    if layout is Layout.MODULAR:
        base = apps / module
        _check_conflict(base, root)
        sibling = base.with_suffix(".py")
        _check_conflict(sibling, root)
        sections = ("api", "contracts", "domain", "infra", "services")
        changes = {base / section / "__init__.py": "" for section in sections}
        changes[base / "__init__.py"] = ""
        changes[base / "providers.py"] = ""
    else:
        sections = ("api", "contracts", "domain", "infra", "services", "providers")
        if layout is Layout.MVC:
            sections = ("controllers", "contracts", "models", "services", "providers", "views")
        changes = {apps / section / f"{module}.py": "" for section in sections}
        for section in sections:
            init = apps / section / "__init__.py"
            if not init.exists():
                changes[init] = ""
    _check_paths(changes, apps, root)
    return changes


def _check_paths(changes: dict[Path, str], apps: Path, root: Path) -> None:
    for path in changes:
        _check_conflict(path, root)
        if not path.is_relative_to(apps):
            continue
        sibling = path.with_suffix("")
        _check_conflict(sibling, root)
        directory = path.parent
        while directory != apps:
            module_path = directory.with_suffix(".py")
            _check_conflict(module_path, root)
            if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                _check_conflict(directory, root)
            directory = directory.parent


def _check_conflict(path: Path, root: Path) -> None:
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"App path already exists: {path.relative_to(root)}")
