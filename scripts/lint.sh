#!/usr/bin/env bash

set -e
set -x

FOLDERS="JRS scripts constants docs Documents users jobs common logs notifications"

poetry run black $FOLDERS
poetry run ruff check $FOLDERS
poetry run mypy $FOLDERS
