# Feature: Multi-Mode Deployment

This document records the changes implemented to make the repository ready for multi-mode deployment, complying with the openenv requirements.

## Changes Completed

1. **Dependency Management**: Added `openenv-core>=0.2.0`, `fastapi`, and `uvicorn` to the project dependencies in `pyproject.toml`.
2. **Lock Generation**: Executed `uv lock` to generate `uv.lock` and stabilize the project environment packages.
3. **App Architecture**: Moved `app.py` into a new `server/app.py` module to correctly segregate the server application logic.
4. **Project Entry Point**: Added a `[project.scripts]` section with `server = "server.app:main"` to ensure the correct mult-mode entrypoint is discoverable by `openenv`.
