"""Module that contains core loading functionality."""

from __future__ import annotations

import typing
import pathlib

from poetry_plugin_dotenv import dotenv


if typing.TYPE_CHECKING:  # pragma: no cover
    from cleo.commands.command import Command
    from cleo.io.io import IO

    from poetry_plugin_dotenv import configurator
    from poetry_plugin_dotenv import logging


def resolve_working_dir(command: Command, io: IO) -> pathlib.Path:
    """Return the directory Poetry treats as the project root for this command.

    Poetry 2 has already changed into ``--directory`` by the time plugins run, and its
    ``project_directory`` is an absolute ``--project`` path, or else ``--directory`` exactly as
    given, which is relative to where Poetry started and therefore means the current directory.
    Poetry 1 neither changes directory nor knows ``--project``, so ``--directory`` is used as given.
    """
    project_directory = getattr(command.application, "project_directory", None)
    if project_directory is not None:
        project_directory = pathlib.Path(project_directory)
        return project_directory if project_directory.is_absolute() else pathlib.Path.cwd()

    directory_option = io.input.option("directory") if io.input.has_option("directory") else None
    return pathlib.Path(directory_option) if directory_option else pathlib.Path.cwd()


def load(logger: logging.Logger, config: configurator.Config, working_dir: pathlib.Path) -> None:
    filepaths = _determine_filepaths(config, working_dir)

    if config.ignore:
        logger.warning("Not loading environment variables. Ignored by configuration")
        return

    if not filepaths:
        logger.warning("Not loading environment variables. No valid dotenv filepaths")
        return

    for filepath in filepaths:
        if filepath.is_file():
            logger.info(f"Loading environment variables: <fg=green>{filepath}</>")  # noqa: G004
            dotenv.core.load(filepath=filepath)
        else:
            logger.error(
                f"Could not load environment variables. The file does not exist: {filepath}"  # noqa: G004
            )


def _determine_filepaths(
    config: configurator.Config,
    working_dir: pathlib.Path,
) -> list[pathlib.Path]:
    if config.location:
        filepaths: list[pathlib.Path] = []

        for location_path in config.location:
            if location_path.is_absolute():
                filepaths.append(location_path.resolve())
            else:
                filepaths.append(working_dir / location_path)

        return filepaths

    for directory in dotenv.core.walk_to_root(working_dir):
        filepath = directory / ".env"
        if filepath.is_file():
            return [filepath]

    return []
