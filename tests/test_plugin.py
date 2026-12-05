"""Module that contains tests for the module that contains plugin definition."""

from __future__ import annotations

import os
import pathlib

from typing import TYPE_CHECKING

from poetry.console.commands.env_command import EnvCommand

from poetry_plugin_dotenv.plugin import DotenvPlugin


if TYPE_CHECKING:
    from collections.abc import Callable

    import pytest
    import pytest_mock


def test_default_dotenv_file(
    mocker: pytest_mock.MockFixture,
    create_dotenv_file: Callable[[dict[str, str], str], None],
    remove_dotenv_file: Callable[[str], None],
) -> None:
    event = mocker.MagicMock()
    event.command = EnvCommand()
    event.io.input.option.return_value = None

    filename = ".env"
    content = {"POSTGRES_USER": "admin"}

    create_dotenv_file(content, filename)

    plugin = DotenvPlugin()
    plugin.load(event)

    remove_dotenv_file(filename)

    assert content["POSTGRES_USER"] == os.environ["POSTGRES_USER"]


def test_dotenv_file_doesnt_exist(
    mocker: pytest_mock.MockFixture,
    remove_dotenv_file: Callable[[str], None],
) -> None:
    event = mocker.MagicMock()
    event.command = EnvCommand()
    event.io.input.option.return_value = None

    remove_dotenv_file(".env")

    plugin = DotenvPlugin()
    plugin.load(event)


def test_dotenv_file_in_poetry_project_directory(
    mocker: pytest_mock.MockFixture,
    tmp_path: pathlib.Path,
) -> None:
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    (project_dir / ".env").write_text("PLUGIN_TEST_PROJECT_DIRECTORY=project\n")

    event = mocker.MagicMock()
    event.command.name = "run"
    event.command.application.project_directory = project_dir
    # Poetry 2 has already changed into --directory, so a relative value no longer resolves
    event.io.input.option.return_value = "project"

    DotenvPlugin().load(event)

    assert os.environ["PLUGIN_TEST_PROJECT_DIRECTORY"] == "project"


def test_dotenv_file_in_directory_option_without_project_directory(
    mocker: pytest_mock.MockFixture,
    tmp_path: pathlib.Path,
) -> None:
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    (project_dir / ".env").write_text("PLUGIN_TEST_DIRECTORY_OPTION=directory\n")

    event = mocker.MagicMock()
    event.command.name = "run"
    event.command.application = mocker.MagicMock(spec=[])
    event.io.input.option.return_value = str(project_dir)

    DotenvPlugin().load(event)

    assert os.environ["PLUGIN_TEST_DIRECTORY_OPTION"] == "directory"


def test_dotenv_file_in_relative_directory_option_after_poetry_changed_into_it(
    mocker: pytest_mock.MockFixture,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    (project_dir / ".env").write_text("PLUGIN_TEST_RELATIVE_DIRECTORY=relative\n")
    monkeypatch.chdir(project_dir)

    event = mocker.MagicMock()
    event.command.name = "run"
    # `poetry -C project` leaves project_directory relative, after Poetry changed into it
    event.command.application.project_directory = pathlib.Path("project")
    event.io.input.option.return_value = "project"

    DotenvPlugin().load(event)

    assert os.environ["PLUGIN_TEST_RELATIVE_DIRECTORY"] == "relative"
