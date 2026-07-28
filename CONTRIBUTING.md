# Contributing

1. Fork the repo and create a feature branch.
2. Install dev dependencies: `pip install -r requirements-dev.txt`
3. Run `pre-commit install` to enable formatting/lint hooks.
4. Keep business logic in `src/` (framework-agnostic, importable by both
   `app/` and `api/`).
5. Add or update tests in `tests/`.
6. Run `make lint` and `make test` before opening a PR.
