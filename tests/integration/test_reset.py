from pathlib import Path

import pytest
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.layouts import Layout
from papilio.cli.new import create_project


@pytest.mark.parametrize("layout", list(Layout))
def test_reset_previews_then_backs_up_selected_file(tmp_path: Path, layout: Layout) -> None:
    root = create_project("shop", tmp_path / "shop", layout)
    platform = root / "src/shop/platform"
    web = platform / "web.py"
    providers = platform / "providers.py"
    original = web.read_bytes()
    web.write_text("custom web content")
    providers.write_text("custom provider content")
    adapter = platform / "integrations/custom.py"
    adapter.write_text("custom integration content")
    config = root / "config.yml"
    config.write_text("custom config content")
    command = ["reset", "platform", "--path", str(root), "--file", "web.py"]
    cli = CliRunner()

    preview = cli.invoke(main, command, terminal_width=160)
    assert preview.exit_code == 0, preview.output
    assert "Preview" in preview.output and "web.py" in preview.output
    assert web.read_text() == "custom web content"
    assert not (root / ".papilio").exists()

    applied = cli.invoke(main, [*command, "--apply"], terminal_width=160)
    assert applied.exit_code == 0, applied.output
    assert web.read_bytes() == original
    (backup,) = (root / ".papilio/backups").iterdir()
    assert (backup / "src/shop/platform/web.py").read_text() == "custom web content"
    assert providers.read_text() == "custom provider content"
    assert adapter.read_text() == "custom integration content"
    assert config.read_text() == "custom config content"


def test_full_reset_restores_missing_file_and_keeps_custom_integration(tmp_path: Path) -> None:
    root = create_project("shop", tmp_path / "shop")
    platform = root / "src/shop/platform"
    (platform / "web.py").unlink()
    custom = platform / "integrations/redis.py"
    custom.write_text("custom producer binding")
    result = CliRunner().invoke(main, ["reset", "platform", "--apply", "--path", str(root)])

    assert result.exit_code == 0, result.output
    assert (platform / "web.py").is_file()
    (backup,) = (root / ".papilio/backups").iterdir()
    assert "src/shop/platform/web.py" in (backup / "manifest.json").read_text()
    assert custom.read_text() == "custom producer binding"
