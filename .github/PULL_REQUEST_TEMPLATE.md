## Description

<!-- Briefly describe what this PR does -->

## Related Issue

<!-- Link the issue this PR addresses, e.g. Closes #123 -->

## Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Other (please describe)

## Checklist

- [ ] My changes follow the repository coding standards
- [ ] Qt tests pass (`cd packages/apps/cross/qt && uv run pytest`)
- [ ] Qt lint passes (`cd packages/apps/cross/qt && uv run ruff check .`)
- [ ] Landing gates pass (`pnpm lint && pnpm typecheck && pnpm test && pnpm build`)
- [ ] Data-package gates pass (`cd packages/data && uv run pytest && uv run ruff check .`)
- [ ] Scientific claims remain bounded and implementation-backed
- [ ] I have updated documentation where needed
