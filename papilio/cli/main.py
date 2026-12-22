from importlib.metadata import version
from pathlib import Path
from subprocess import CalledProcessError
from typing import Annotated, Never

import typer
from papilio_cli import Terminal
from papilio_cli.output import table
from ruamel.yaml.error import YAMLError
from tomlkit.exceptions import ParseError

from ._display import installation
from .agents import agent_actions, agent_files, new_agents
from .apps import plan_app
from .catalog import capabilities, select
from .changes import apply_changes
from .features import write_new_files
from .layouts import Layout
from .new import create_project
from .project import doctor, plan_add, read_starter
from .quality import CheckTool, check_commands, check_paths, project_python, run_checks
from .reset import plan_reset, reset_platform
from .tools import DevelopmentTool, install_tools, plan_tool_groups, run_tool

app = typer.Typer(no_args_is_help=True, pretty_exceptions_show_locals=False)


@app.callback(invoke_without_command=True, no_args_is_help=True)
def root(
    show_version: Annotated[
        bool, typer.Option("--version", "-V", help="Show the installed version.", is_eager=True)
    ] = False,
) -> None:
    """Create and manage Papilio projects."""
    if show_version:
        installed_version = version("papilio-framework")
        Terminal().out.print(installed_version, highlight=False)
        raise typer.Exit()


@app.command()
def new(
    name: str,
    path: Annotated[Path | None, typer.Option(help="Destination directory.")] = None,
    layout: Annotated[Layout, typer.Option(help="Project architecture.")] = Layout.MODULAR,
    agents: Annotated[
        list[str] | None,
        typer.Option(
            "--agent",
            help="Include project guidance for this agent. Repeat to replace PAPILIO_AGENTS.",
        ),
    ] = None,
    no_agents: Annotated[bool, typer.Option("--no-agents", help="Ignore PAPILIO_AGENTS.")] = False,
) -> None:
    """Create a Papilio project."""
    try:
        selected = new_agents(agents, disabled=no_agents)
        project = create_project(name, path, layout, agents=selected)
    except (ValueError, OSError) as exc:
        _failed(exc)
    Terminal().out.print(f"Created {project}", markup=False, highlight=False, style="green")


@app.command("list")
def list_capabilities(group: Annotated[str | None, typer.Argument()] = None) -> None:
    """List selectable capabilities and the kind of setup each provides."""
    try:
        entries = capabilities(group)
    except ValueError as exc:
        _failed(exc)
    terminal = Terminal()
    if group is None:
        groups: dict[str, int] = {}
        for entry in entries:
            groups[entry.group] = groups.get(entry.group, 0) + 1
        overview = [(name, str(size), f"papilio list {name}") for name, size in groups.items()]
        integrations = capabilities("integration")
        count = len(integrations)
        overview.insert(0, ("integration", str(count), "papilio list integration"))
        summary = table(("Group", "Options", "Explore"), overview, title="Capabilities")
        terminal.out.print(summary)
        return
    rows = ((entry.name, entry.requirement, entry.mode, entry.description) for entry in entries)
    output = table(("Option", "Dependency", "Setup", "Purpose"), rows, title=group)
    terminal.out.print(output)


@app.command()
def add(
    group: Annotated[
        str, typer.Argument(help="App, feature, agents, tool, or a group from papilio list.")
    ],
    options: Annotated[list[str] | None, typer.Argument()] = None,
    broker: Annotated[str | None, typer.Option(help="Task broker.")] = None,
    name: Annotated[
        str | None, typer.Option("--name", help="Separate Taskiq or FastStream instance.")
    ] = None,
    app_name: Annotated[str | None, typer.Option("--app", help="Owner of a new feature.")] = None,
    path: Annotated[Path, typer.Option(help="Project directory.")] = Path("."),
    dry_run: Annotated[bool, typer.Option(help="Preview without editing files.")] = False,
) -> None:
    """Add an app, agent instructions, dependency, integration or development tool.

    Add a capability with papilio add feature products --app shop.
    See papilio list integration. Combine clients with papilio add integration
    aiohttp grpc. Choose a worker with papilio add tasks taskiq --broker redis.
    """
    root = path.absolute()
    if group == "feature" and name is None:
        _add_feature(root, options or [], app_name, broker, dry_run=dry_run)
        return
    if app_name is not None:
        error = ValueError("Use --app with papilio add feature NAME.")
        _failed(error)
    if group == "agents":
        if broker is not None or name is not None or not options:
            error = ValueError("Usage: papilio add agents AGENT [AGENT ...]")
            _failed(error)
        _add_agents(root, options, dry_run=dry_run)
        return
    if group == "tool":
        if broker is not None or name is not None or not options:
            error = ValueError("Usage: papilio add tool graphify|ast-grep")
            _failed(error)
        try:
            unique = dict.fromkeys(DevelopmentTool(option) for option in options)
            tools = list(unique)
        except ValueError as exc:
            _failed(exc)
        _add_tools(root, tools, dry_run=dry_run)
        return
    if group == "app":
        if broker is not None or name is not None or not options or len(options) != 1:
            usage_error = ValueError("Usage: papilio add app NAME")
            _failed(usage_error)
        _add_app(root, options[0], dry_run=dry_run)
        return
    _add_capabilities(root, group, options or [], broker, name, dry_run=dry_run)


def _add_capabilities(
    root: Path,
    group: str,
    options: list[str],
    broker: str | None,
    name: str | None,
    *,
    dry_run: bool,
) -> None:
    terminal = Terminal()
    try:
        choices = select(group, options, broker, instance=name)
        changes = plan_add(root, choices)
        if not dry_run and changes:
            with installation(terminal, "Applying project capabilities", 1) as advance:
                apply_changes(root, changes)
                advance("Project capabilities updated")
    except (ValueError, OSError, ParseError, YAMLError) as exc:
        _failed(exc)
    if changes:
        rows = [
            ("Preview" if dry_run else "Updated", file.relative_to(root).as_posix())
            for file in changes
        ]
        title = "Capability preview" if dry_run else "Project capabilities"
        output = table(("Action", "File"), rows, title=title)
        terminal.out.print(output)
    else:
        terminal.message("Project is already up to date.")
    if any(entry.mode == "dependency" for entry in choices):
        terminal.message("Dependency selections are recorded in pyproject.toml.")
    if changes and not dry_run:
        terminal.message("Install updated dependencies with: python -m pip install -e .")


def _add_agents(root: Path, agents: list[str], *, dry_run: bool) -> None:
    try:
        starter = read_starter(root)
        files = agent_files(root, starter.layout, agents)
        actions = agent_actions(root, files, agents)
        conflicts = [path for path, action in actions.items() if action == "Conflict"]
        if not dry_run and not conflicts:
            changes = {path: files[path] for path, action in actions.items() if action == "Create"}
            write_new_files(changes)
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)

    terminal = Terminal()
    for path, action in actions.items():
        relative = path.relative_to(root).as_posix()
        if action == "Create" and not dry_run and not conflicts:
            action = "Created"
        terminal.out.print(f"{action}  {relative}", markup=False, highlight=False, soft_wrap=True)
    if conflicts:
        if root / "AGENTS.override.md" in conflicts:
            terminal.message(
                "Codex reads AGENTS.override.md first. Merge its rules and move it aside.",
                tone="error",
            )
        terminal.message(
            "No files written. Review conflicting paths and merge changes manually.", tone="error"
        )
        raise typer.Exit(1)


def _add_feature(
    root: Path, options: list[str], owner: str | None, broker: str | None, *, dry_run: bool
) -> None:
    if broker is not None or len(options) != 1 or owner is None:
        error = ValueError("Usage: papilio add feature NAME --app APP")
        _failed(error)
    _add_app(root, options[0], dry_run=dry_run, owner=owner)


def _add_app(root: Path, name: str, *, dry_run: bool, owner: str | None = None) -> None:
    terminal = Terminal()
    try:
        changes = plan_app(root, name, owner=owner)
        if owner and not any(file.name == "providers.py" for file in changes):
            terminal.message(
                f"Custom providers.py preserved. Register the {name} service in {owner} manually."
            )
        rows: list[tuple[str, str]] = []
        for file in changes:
            action = "Updated" if file.exists() else "Created"
            rows.append(("Preview" if dry_run else action, file.relative_to(root).as_posix()))
        if not dry_run:
            with installation(terminal, "Creating app files", 1) as advance:
                if owner:
                    apply_changes(root, changes)
                else:
                    write_new_files(changes)
                advance("App files are ready")
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    output = table(("Action", "File"), rows, title=f"App · {name}")
    terminal.out.print(output)


def _add_tools(root: Path, tools: list[DevelopmentTool], *, dry_run: bool) -> None:
    terminal = Terminal()
    manifest = root / "pyproject.toml"
    try:
        original = manifest.read_text(encoding="utf-8")
        updated = plan_tool_groups(original, tools)
        if not dry_run:
            label = f"Preparing tools: {', '.join(tools)}"
            with installation(terminal, label, 3) as advance:
                diagnostics = install_tools(root, tools, updated, advance)
                advance("Saving tool settings")
                if manifest.read_text(encoding="utf-8") != original:
                    raise ValueError(
                        "pyproject.toml changed during tool installation. Run the command again."
                    )
                if updated != original:
                    manifest.write_text(updated, encoding="utf-8")
                advance("Development tools are ready")
            if diagnostics:
                terminal.err.print(diagnostics, markup=False, highlight=False, soft_wrap=True)
    except CalledProcessError as exc:
        details = exc.stderr or exc.stdout
        if isinstance(details, bytes):
            details = details.decode(errors="replace")
        if isinstance(details, str) and details.strip():
            details_text = details.strip()
            terminal.err.print(details_text, markup=False, highlight=False, soft_wrap=True)
        terminal.message(f"Tool installation failed with exit code {exc.returncode}.", tone="error")
        raise typer.Exit(1) from exc
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    if updated != original:
        action = "Preview" if dry_run else "Updated"
        title = "Tool installation preview" if dry_run else "Installed development tools"
        output = table(("Action", "File"), [(action, manifest.name)], title=title)
        terminal.out.print(output)
    for tool in tools:
        if dry_run:
            terminal.message(f"Will install {tool} in .papilio/tools/")
        else:
            terminal.message(f"{tool} is ready. Run papilio tool {tool} --help", tone="success")


@app.command(
    "tool",
    context_settings={
        "allow_extra_args": True,
        "allow_interspersed_args": False,
        "ignore_unknown_options": True,
    },
)
def tool_command(ctx: typer.Context, tool: DevelopmentTool) -> None:
    """Run an installed development tool with its native arguments."""
    try:
        root = Path.cwd()
        status = run_tool(root, tool, ctx.args)
    except (ValueError, OSError) as exc:
        _failed(exc)
    if status:
        raise typer.Exit(status)


@app.command("doctor")
def check(path: Annotated[Path, typer.Option(help="Project directory.")] = Path(".")) -> None:
    """Check configuration fields required by enabled integrations."""
    terminal = Terminal()
    try:
        issues = doctor(path)
    except (ValueError, OSError, ParseError, YAMLError) as exc:
        _failed(exc)
    if issues:
        for issue in issues:
            terminal.message(issue, tone="error")
        raise typer.Exit(1)
    terminal.message("Project configuration is valid.", tone="success")


@app.command("check")
def quality(
    apps: Annotated[
        list[str] | None, typer.Option("--app", help="App to check. Repeatable.")
    ] = None,
    layers: Annotated[
        list[str] | None, typer.Option("--layer", help="Layer to check. Repeatable.")
    ] = None,
    tool: Annotated[CheckTool, typer.Option(help="Quality tool to run.")] = CheckTool.ALL,
    path: Annotated[Path, typer.Option(help="Project directory.")] = Path("."),
    python: Annotated[Path | None, typer.Option(help="Project Python executable.")] = None,
    fix: Annotated[bool, typer.Option(help="Apply Ruff fixes and formatting.")] = False,
) -> None:
    """Run Ruff and Pyright for a project, apps, or layers."""
    root = path.absolute()
    try:
        scope = check_paths(root, apps or [], layers or [])
        interpreter = project_python(root, python)
        commands = check_commands(root, interpreter, scope, tool, fix=fix)
        label = ", ".join(str(target) for target in scope) or "whole project"
        Terminal().message(f"Checking {label}")
        status = run_checks(root, commands)
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    if status:
        raise typer.Exit(status)


@app.command()
def reset(
    target: Annotated[str, typer.Argument(help="Starter component to reset.")],
    path: Annotated[Path, typer.Option(help="Project directory.")] = Path("."),
    files: Annotated[
        list[Path] | None, typer.Option("--file", help="Platform file to reset. Repeatable.")
    ] = None,
    apply: Annotated[bool, typer.Option(help="Back up and restore the selected files.")] = False,
) -> None:
    """Preview or restore managed platform files from the starter."""
    if target != "platform":
        error = ValueError("Usage: papilio reset platform")
        _failed(error)
    root = path.absolute()
    try:
        changes = plan_reset(root, files or [])
        backup = reset_platform(root, changes) if apply and changes else None
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    terminal = Terminal()
    if not changes:
        terminal.message("Selected platform files match the starter.")
        return
    action = "Restored" if apply else "Preview"
    rows = [(action, file.relative_to(root).as_posix()) for file in changes]
    output = table(("Action", "File"), rows, title="Platform files")
    terminal.out.print(output)
    if backup is not None:
        terminal.message(f"Backup: {backup.relative_to(root)}", tone="success")


def _failed(error: Exception) -> Never:
    text = str(error)
    Terminal().message(text, tone="error")
    raise typer.Exit(1) from error
