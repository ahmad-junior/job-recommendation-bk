## Keeping Backend and API Dependencies Up to Date

This article explains how to keep backend and API dependencies up to date for any Python application following our development methodologies. Please recall that our automated dependency bot automatically creates pull requests for updates. This article focuses on how to take those updates all the way to production. We have two types of dependencies: **“dev”** for development dependencies and **“main”** for production dependencies.

### Development Dependencies

#### 1. Review Dependabot Pull Request:
- Navigate to the PR raised by Dependabot for the project.
- Examine the list of packages provided in the PR to identify the version changes (from and to).

#### 2. Check Release Notes or ChangeLog:
- Investigate the release notes or changelog for each upgraded package.
- Pay special attention to any BREAKING CHANGES or potential modifications that may affect the existing code.

#### 3. Copy Branch Name and Checkout Locally:
- Copy the branch name associated with the Dependabot PR.
- Checkout to this branch in your local repository.

#### 4. Install all Proposed Updated Packages:
- Execute the following command to install the upgraded libraries:

    ```bash
    poetry sync --no-root
    ```

    or use the following command, but it's deprecated:
    ```bash
    poetry install --sync --no-root
    ```

#### 5. Upgrade Sub-Dependencies:
- Run the command below to upgrade sub-dependencies:

    ```bash
    poetry update --only dev
    ```

#### 6. Review and Implement Dev Dependency Changes:
- Inspect any proposed changes by dev dependencies like `black` or `ruff`. For example, run:

    ```bash
    ./scripts/lint.sh
    ```

- If modifications are suggested, implement and thoroughly review each line of changed code.

#### 7. Update Pre-commit Config:
- Since packages were upgraded both locally and in `pyproject.toml`, update the pre-commit config as well using the command:

    ```bash
    poetry run pre-commit autoupdate
    ```

#### 8. Review and Push Changes:
- Review the changes made to the codebase and pre-commit config.
- Push the changes to the branch.

#### 9. Finalize and Merge:
- After ensuring all checks pass successfully, execute the command:

    ```bash
    @dependabot squash and merge
    ```

### Production Dependencies

#### 1. Review Dependabot Pull Request:
- Navigate to the PR raised by Dependabot for the project.
- Examine the list of packages provided in the PR to identify the version changes (from and to).

#### 2. Check Release Notes or ChangeLog:
- Investigate the release notes or changelog for each upgraded package.
- Pay special attention to any BREAKING CHANGES or potential modifications that may affect the existing code.

#### 3. Copy Branch Name and Checkout Locally:
- Copy the branch name associated with the Dependabot PR.
- Checkout to this branch in your local repository.

#### 4. Install all Proposed Updated Packages:
- Execute the following command to install the upgraded libraries:

    ```bash
    poetry sync --no-root
    ```

    or use the following command, but it's deprecated:
    ```bash
    poetry install --sync --no-root
    ```

#### 5. Upgrade Sub-Dependencies:
- Run the command below to upgrade sub-dependencies:

    ```bash
    poetry update --only main
    ```

#### 6. Manual Upgrade to Djagno, Django Rest Framework:
- Check if FastAPI, SQLAlchemy, and Pydantic need upgrades.
- If Dependabot does not handle FastAPI upgrades (common if Pydantic is not upgraded), manually add the latest stable version:

    ```bash
    poetry add django@5.1
    ```

#### 7. Thoroughly Review Critical Packages:
- For Django and Django Rest Framework, go to each package's website and GitHub.
- Review the changelog and release notes carefully to ensure there are no breaking changes.

#### 8. Check for Unupgraded Packages:
- Run the following command to identify packages not upgraded by Dependabot:

    ```bash
    poetry show --outdated --only main
    ```

- Focus on upgrading only those dependencies mentioned in the project's `pyproject.toml` file that concern your specific library.

#### 9. Exercise Caution:
- Be extremely cautious when upgrading Django, and Django Rest Framework and any import package, as these packages are critical for production stability.

#### 10. Review and Push Changes:
- Review the changes made to the codebase and confirm that critical packages are upgraded appropriately.
- Push the changes to the branch.

#### 11. Finalize and Merge:
- After ensuring all checks pass successfully, execute the command:

    ```bash
    @dependabot squash and merge
    ```

#### 12. Pro Tip!
> If you don't want to dependabot as author of the commit, you can do all the stuff manually,
> and then squash the commit with your name as author.
> This is useful if you want to keep the commit history clean and avoid cluttering it with automated commits.

#### 13. Dependency Updates

> The following tools are useful for managing and updating dependencies automatically:

| Tool         | Purpose                     | Location |
|--------------|-----------------------------|----------|
| Dependabot   | Updates pip dependencies    | [.github/dependabot.yml](.github/dependabot.yml) |
| Pre-commit   | Updates hook versions       | [.github/workflows/pre-commit-autoupdate.yml](.github/workflows/pre-commit-autoupdate.yml) |
