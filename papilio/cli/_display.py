from collections.abc import Callable, Generator
from contextlib import contextmanager

from papilio_cli import Terminal
from papilio_cli.interaction import progress


@contextmanager
def installation(
    terminal: Terminal, message: str, total: int, /
) -> Generator[Callable[[str], None], None, None]:
    with progress(console=terminal.err) as display:
        task = display.add_task(message, total=total)
        if display.disable:
            terminal.message(message)

        def advance(message: str) -> None:
            display.update(task, description=message, advance=1)
            if display.disable:
                terminal.message(message)

        yield advance
