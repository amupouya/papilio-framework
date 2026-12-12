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
from .agent_tools import AgentTool, install_agent_tools, plan_tool_groups, run_agent_tool
from .agents import plan_agents, plan_tool_skills
from .apps import plan_app
from .catalog import capabilities, select
from .features import write_new_files
from .layouts import Layout
from .new import create_project
from .project import doctor, plan_add
from .quality import CheckTool, check_commands, check_paths, project_python, run_checks
from .reset import plan_reset, reset_platform

app = typer.Typer(no_args_is_help=True, pretty_exceptions_show_locals=False)


@app.callback(invoke_without_command=True, no_args_is_help=True)
def root(
    show_version: Annotated[
        bool, typer.Option("--version", "-V", help="Show the installed version.", is_eager=True)
    ] = False,
) -> None:
    """Create and manage Papilio projects."""
    if show_version:
        Terminal().out.print(version("papilio-framework"), highlight=False)
        raise typer.Exit()


@app.command()
def new(
    name: str,
    path: Annotated[Path | None, typer.Option(help="Destination directory.")] = None,
    layout: Annotated[Layout, typer.Option(help="Project architecture.")] = Layout.MODULAR,
) -> None:
    """Create a Papilio project."""
    try:
        project = create_project(name, path, layout)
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
        terminal.out.print(table(("Group", "Options", "Explore"), overview, title="Capabilities"))
        return
    rows = ((entry.name, entry.requirement, entry.mode, entry.description) for entry in entries)
    terminal.out.print(table(("Option", "Dependency", "Setup", "Purpose"), rows, title=group))


@app.command()
def add(
    group: Annotated[str, typer.Argument(help="App, agents, tool, or a group from papilio list.")],
    options: Annotated[list[str] | None, typer.Argument()] = None,
    broker: Annotated[str | None, typer.Option(help="Task broker.")] = None,
    path: Annotated[Path, typer.Option(help="Project directory.")] = Path("."),
    dry_run: Annotated[bool, typer.Option(help="Preview without editing files.")] = False,
    agents: Annotated[
        list[str] | None,
        typer.Option("--agent", help="Add a tool skill for this agent. Repeatable."),
    ] = None,
) -> None:
    """Add an app, dependency, integration or development tool."""
    root = path.absolute()
    if agents and group != "tool":
        _failed(ValueError("--agent applies to papilio add tool."))
    if group == "tool":
        if broker is not None or not options:
            _failed(ValueError("Usage: papilio add tool graphify|ast-grep [--agent PROFILE]"))
        try:
            tools = list(dict.fromkeys(AgentTool(option) for option in options))
        except ValueError as exc:
            _failed(exc)
        _add_tools(root, tools, agents or [], dry_run=dry_run)
        return
    if group == "app":
        if broker is not None or not options or len(options) != 1:
            _failed(ValueError("Usage: papilio add app NAME"))
        _add_app(root, options[0], dry_run=dry_run)
        return
    if group == "agents":
        if broker is not None:
            _failed(ValueError("--broker applies to task integrations."))
        _add_agents(root, options or [], dry_run=dry_run)
        return
    terminal = Terminal()
    try:
        choices = select(group, options or [], broker)
        changes = plan_add(root, choices)
        if not dry_run and changes:
            with installation(terminal, "Applying project capabilities", 1) as advance:
                for file, text in changes.items():
                    file.write_text(text, encoding="utf-8")
                advance("Project capabilities updated")
    except (ValueError, OSError, ParseError, YAMLError) as exc:
        _failed(exc)
    if changes:
        rows = [
            ("Preview" if dry_run else "Updated", str(file.relative_to(root))) for file in changes
        ]
        title = "Capability preview" if dry_run else "Project capabilities"
        terminal.out.print(table(("Action", "File"), rows, title=title))
    else:
        terminal.message("Project is already up to date.")
    if any(entry.mode == "dependency" for entry in choices):
        terminal.message("Dependency selections are recorded in pyproject.toml.")
    if changes and not dry_run:
        terminal.message("Install updated dependencies with: python -m pip install -e .")


def _add_app(root: Path, name: str, *, dry_run: bool) -> None:
    terminal = Terminal()
    try:
        changes = plan_app(root, name)
        if not dry_run:
            with installation(terminal, "Creating app files", 1) as advance:
                write_new_files(changes)
                advance("App files are ready")
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    action = "Preview" if dry_run else "Created"
    rows = [(action, str(file.relative_to(root))) for file in changes]
    terminal.out.print(table(("Action", "File"), rows, title=f"App · {name}"))


def _add_agents(root: Path, options: list[str], *, dry_run: bool) -> None:
    terminal = Terminal()
    try:
        changes, present = plan_agents(root, options)
        if not dry_run and changes:
            with installation(terminal, "Installing agent guides and skills", 1) as advance:
                write_new_files(changes)
                advance("Agent guides and skills are ready")
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    action = "Preview" if dry_run else "Created"
    rows = [(action, str(path.relative_to(root))) for path in changes]
    rows.extend(("Kept", str(path.relative_to(root))) for path in present)
    terminal.out.print(table(("Action", "File"), rows, title="Agent guides and skills"))


def _add_tools(root: Path, tools: list[AgentTool], agents: list[str], *, dry_run: bool) -> None:
    terminal = Terminal()
    manifest = root / "pyproject.toml"
    try:
        changes, updates, present = plan_tool_skills(root, tools, agents)
        original = manifest.read_text(encoding="utf-8")
        updated = plan_tool_groups(original, tools)
        if not dry_run:
            label = f"Preparing tools: {', '.join(tools)}"
            with installation(terminal, label, 3) as advance:
                diagnostics = install_agent_tools(root, tools, updated, advance)
                advance("Saving tool settings and skills")
                if manifest.read_text(encoding="utf-8") != original:
                    raise ValueError(
                        "pyproject.toml changed during tool installation. Run the command again."
                    )
                changes, updates, present = plan_tool_skills(root, tools, agents)
                write_new_files(changes)
                for path, content in updates.items():
                    path.write_text(content, encoding="utf-8")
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
            terminal.err.print(details.strip(), markup=False, highlight=False, soft_wrap=True)
        terminal.message(f"Tool installation failed with exit code {exc.returncode}.", tone="error")
        raise typer.Exit(1) from exc
    except (ValueError, OSError, ParseError) as exc:
        _failed(exc)
    action = "Preview" if dry_run else "Created"
    rows = [(action, str(file.relative_to(root))) for file in changes]
    rows.extend(
        ("Preview" if dry_run else "Updated", str(path.relative_to(root))) for path in updates
    )
    if updated != original:
        rows.append(("Preview" if dry_run else "Updated", manifest.name))
    rows.extend(("Kept", str(file.relative_to(root))) for file in present)
    title = "Tool installation preview" if dry_run else "Installed development tools"
    if rows:
        terminal.out.print(table(("Action", "File"), rows, title=title))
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
def tool_command(ctx: typer.Context, tool: AgentTool) -> None:
    """Run an installed agent tool with its native arguments."""
    try:
        status = run_agent_tool(Path.cwd(), tool, ctx.args)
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
        _failed(ValueError("Usage: papilio reset platform"))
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
    rows = [(action, str(file.relative_to(root))) for file in changes]
    terminal.out.print(table(("Action", "File"), rows, title="Platform files"))
    if backup is not None:
        terminal.message(f"Backup: {backup.relative_to(root)}", tone="success")


def _failed(error: Exception) -> Never:
    Terminal().message(str(error), tone="error")
    raise typer.Exit(1) from error
