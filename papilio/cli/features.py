from collections.abc import Mapping
from contextlib import suppress
from importlib.resources import files
from keyword import iskeyword
from pathlib import Path
from re import fullmatch
from string import Template

from .layouts import Layout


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


def feature_files(
    apps: Path, package: str, layout: Layout, slug: str, module: str, *, app: str | None = None
) -> dict[Path, str]:
    paths = layout.feature_paths(module, app=app)
    names = {
        key: f"{package}.apps.{path.removesuffix('.py').replace('/', '.')}"
        for key, path in paths.items()
    }
    class_name = "".join(part.capitalize() for part in module.split("_"))
    values = {
        "package": package,
        "domain": names["domain/data.py"],
        "contract": names.get("contracts/services.py", names["domain/data.py"]),
        "service": names["services/read.py"],
        "slug": slug,
        "module": module,
        "status_type": f"{class_name}Status",
        "reader": f"{class_name}Reader",
        "read_service": f"Read{class_name}",
        "view_import": "",
        "view": "Result(data=status)",
    }
    contract = values["contract"]
    domain = values["domain"]
    values["domain_imports"] = (
        f"from {domain} import {values['reader']}, {values['status_type']}"
        if contract == domain
        else (
            f"from {contract} import {values['reader']}\n"
            f"from {domain} import {values['status_type']}"
        )
    )
    values["route_name"] = f"{app}_{module}" if app else module
    if app is not None:
        owner_slug = app.replace("_", "-")
        values["slug"] = f"{owner_slug}/{slug}"
    if layout is Layout.MVC:
        values["view_import"] = f"\nfrom {names['view.py']} import {module}_view"
        values["view"] = f"{module}_view(status)"

    source = files("papilio").joinpath("_templates", "feature")
    output: dict[Path, str] = {}
    for filename, destination in paths.items():
        path = apps / destination
        directory = path.parent
        while directory != apps:
            init = directory / "__init__.py"
            if not init.exists():
                output.setdefault(init, "")
            directory = directory.parent
        source_name = (
            "domain/feature.py"
            if layout is Layout.MODULAR and filename == "domain/data.py"
            else filename
        )
        source_text = source.joinpath(f"{source_name}.tmpl").read_text(encoding="utf-8")
        template = Template(source_text)
        if layout is Layout.MODULAR and filename == "cli.py":
            output[path] = template.substitute(values, contract=f"..domain.{module}")
        elif layout is Layout.MODULAR and filename == "providers.py":
            output[path] = template.substitute(
                values, contract=f".domain.{module}", service=f".services.{module}"
            )
        else:
            output[path] = template.substitute(values)
    return output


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
