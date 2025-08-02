# Job Recommendations System

[![build-status-image]][build-status]

## Overview

This project is a Django-based app developed using Python ^3.13.

## Prerequisites

Before you begin, ensure you have the following prerequisites installed:

- Python 3.12 or 3.13 (you can install it directly or use [pyenv](https://github.com/pyenv/pyenv))
- [Poetry](https://python-poetry.org/) (a dependency manager for Python)
- [Pre-commit](https://pre-commit.com/) (optional for developers)


## Getting Started

Follow these steps to set up and run the project:

1. **Clone the Repository:**

    ```bash
    git clone https://github.com/ahmad-junior/job-recommendation-bk.git
    cd job-recommendation-bk
    ```

2. **Install Dependencies:**

    ```bash
    poetry install
    ```

3. **Copy Environment Variables:**

    ```bash
    cp .env.example .env
    ```

4. **Update Environment Variables:**

    Edit the `.env` file and update the values according to your configuration.

5. **Run the Development Server:**

    ```bash
    python manage.py runserver
    ```

    The application will be accessible at [http://127.0.0.1:8000/api/job-recommendation-system/](http://127.0.0.1:8000/api/job-recommendation-system/).
    You can view the swagger docs at [http://127.0.0.1:8000/api/job-recommendation-system/schema/swagger-ui/](http://127.0.0.1:8000/api/job-recommendation-system/schema/swagger-ui/)

## Developer Setup

If you're a developer contributing to this project, it is recommended to set up pre-commit hooks. Follow these steps:

1. **Install pre-commit:**

    ```bash
    pre-commit install
    ```

2. **Run Pre-commit on Every Commit:**

    With pre-commit installed, it will automatically run checks on your code every time you make a commit.


## Coding Standards
See [CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md) for guidelines.

## Contributing
See [CONTRIBUTING.md](.github/CONTRIBUTING.md) for guidelines.

## Dependencies Update Guide
See [Dependencies Update](docs/dependencies_upgrade.md) for guidelines.

## License
This project is licensed under the [MIT License](LICENSE).

[build-status-image]: https://github.com/ahmad-junior/job-recommendation-bk/actions/workflows/pull_requests_actions.yaml/badge.svg
[build-status]: https://github.com/ahmad-junior/job-recommendation-bk/actions/workflows/pull_requests_actions.yaml
