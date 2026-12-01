"""Репозиторий не должен хранить локальные секреты."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_gitignore_excludes_env_but_keeps_example() -> None:
    lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    rules = [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]
    assert ".env" in rules
    assert "!.env.example" in rules


def test_example_env_contains_placeholders() -> None:
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "SECRET_KEY=change-me" in text
    assert "POSTGRES_PASSWORD=change-me" in text
    for line in text.splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        _, value = line.split("=", 1)
        assert "BEGIN PRIVATE KEY" not in value
        assert "AKIA" not in value


def test_entrypoint_does_not_print_environment() -> None:
    script = (ROOT / "docker" / "entrypoint.sh").read_text(encoding="utf-8")
    assert script.startswith("#!/bin/sh\n")
    assert "set -eu" in script
    assert "printenv" not in script
    assert 'echo "$POSTGRES_PASSWORD"' not in script
    assert "\r" not in script
