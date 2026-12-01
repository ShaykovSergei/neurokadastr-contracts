"""Ожидание PostgreSQL перед стартом процесса в контейнере."""

from __future__ import annotations

from config.db import wait_for_database
from config.env import assert_python_version


def main() -> None:
    assert_python_version()
    wait_for_database()


if __name__ == "__main__":
    main()
