from enum import StrEnum


class Layout(StrEnum):
    MODULAR = "modular"
    LAYERED = "layered"
    MVC = "mvc"

    @property
    def api_section(self) -> str:
        return "controllers" if self is Layout.MVC else "api"

    @property
    def cli_owner(self) -> str:
        if self is Layout.MODULAR:
            return 'module.__name__.rsplit(f".{discovery.cli}.", 1)[0].rsplit(".", 1)[-1]'
        return 'module.__name__.rsplit(".", 1)[-1]'

    def feature_paths(self, name: str, *, app: str | None = None) -> dict[str, str]:
        if self is Layout.MODULAR:
            owner = name if app is None else app
            return {
                "api/public.py": f"{owner}/api/{name}.py",
                "domain/data.py": f"{owner}/domain/{name}.py",
                "services/read.py": f"{owner}/services/{name}.py",
                "providers.py": f"{owner}/providers.py",
                "cli.py": f"{owner}/cli/{name}.py",
            }
        if self is Layout.LAYERED:
            return {
                "api/public.py": f"api/{name}.py",
                "contracts/services.py": f"contracts/{name}.py",
                "domain/data.py": f"domain/{name}/data.py",
                "services/read.py": f"services/{name}.py",
                "providers.py": f"providers/{name}.py",
                "cli.py": f"cli/{name}.py",
            }
        return {
            "api/public.py": f"controllers/{name}.py",
            "contracts/services.py": f"contracts/{name}.py",
            "domain/data.py": f"models/{name}.py",
            "services/read.py": f"services/{name}.py",
            "providers.py": f"providers/{name}.py",
            "cli.py": f"cli/{name}.py",
            "view.py": f"views/{name}.py",
        }
