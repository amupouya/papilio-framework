from importlib.resources import files
from json import dumps
from pathlib import Path
from string import Template

from .features import app_names, feature_files
from .layouts import Layout
from .project import read_starter


def plan_app(root: Path, name: str, *, owner: str | None = None) -> dict[Path, str]:
    slug, module = app_names(name)
    starter = read_starter(root)
    package, layout = starter.package, starter.layout
    apps = root / "src" / package / "apps"
    if not (apps / "__init__.py").is_file():
        raise ValueError(f"App package not found at {apps.relative_to(root)}.")

    app = None
    if owner is not None:
        _, app = app_names(owner)
        if layout is not Layout.MODULAR:
            raise ValueError("An app-owned feature requires the modular layout.")
        owner_path = apps / app
        if owner_path.is_symlink() or not (owner_path / "__init__.py").is_file():
            raise ValueError(f"Create the app first with papilio add app {owner}.")
    elif layout is Layout.MODULAR:
        _check_conflict(apps / module, root)
    changes = feature_files(apps, package, layout, slug, module, app=app)
    checks = root / "tests" / "integration"
    if checks.is_dir():
        source = files("papilio").joinpath("_templates", "feature", "tests", "test_app.py.tmpl")
        source_text = source.read_text(encoding="utf-8")
        template = Template(source_text)
        identity = f"{app}_{module}" if app else module
        route = f"{app.replace('_', '-')}/{slug}" if app else slug
        commands = [app.replace("_", "-"), slug, "show"] if app else [slug, "show"]
        command_args = dumps(commands)
        changes[checks / f"test_{identity}_app.py"] = template.substitute(
            package=package, module=identity, slug=route, commands=command_args
        )

    provider = apps / app / "providers.py" if app else None
    if provider is not None and provider.is_file() and not provider.is_symlink():
        addition = changes.pop(provider)
        source = provider.read_text(encoding="utf-8")
        updated = _extend_provider(source, addition)
    else:
        updated = None
    _check_paths(changes, apps, root)
    if provider is not None and updated is not None:
        changes[provider] = updated
    return changes


def _extend_provider(source: str, addition: str) -> str | None:
    """Extend the starter's imports and bindings, leaving custom wiring alone."""
    header, imports, bindings = addition.split("\n\n")
    declaration, registration = bindings.splitlines()
    prefix, _, body = source.partition("\n\n")
    existing, _, wiring = body.partition("\n\n")
    if prefix != header or not wiring.startswith(declaration + "\n"):
        return None
    lines = existing.splitlines()
    if not all(line.startswith(("from .domain.", "from .services.")) for line in lines):
        return None
    new_imports = imports.splitlines()
    lines.extend(new_imports)
    lines.sort()
    merged = "\n".join(lines)
    return f"{header}\n\n{merged}\n\n{wiring.rstrip()}\n{registration}\n"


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
