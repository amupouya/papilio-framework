import pytest


@pytest.fixture(autouse=True)
def isolate_agent_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PAPILIO_AGENTS", raising=False)
    monkeypatch.delenv("PAPILIO_STANDARDS_DIR", raising=False)
