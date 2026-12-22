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
