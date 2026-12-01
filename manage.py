#!/usr/bin/env python
"""Точка входа Django для локальных команд."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    from config.env import assert_python_version, load_local_env

    assert_python_version()
    if "test" in sys.argv:
        os.environ["NEUROKADASTR_SKIP_DOTENV"] = "1"
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
    else:
        load_local_env(project_root)
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
