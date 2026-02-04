#!/usr/bin/env bash

set -e
set -x

FOLDERS="common constants docs Documents smart_engine jobs JRS logs notifications scripts stats users"

poetry run black $FOLDERS
poetry run ruff check $FOLDERS
poetry run mypy $FOLDERS
