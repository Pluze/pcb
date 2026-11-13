# Contributing

## Start Here

Read the repository and scoped `AGENTS.md` files, then the relevant skill and target design documentation. Preserve unrelated work and use a short-lived branch for independent changes after initial repository setup.

## Changes

- Follow the directory contract in [`Designs/AGENTS.md`](Designs/AGENTS.md).
- Record final specifications, sources, interfaces and fabrication constraints.
- Update `VALIDATION.md` with measured ERC/DRC and visual-review evidence.
- Keep generated scratch data in the operating-system temporary directory or ignored `.work/`.
- Do not commit KiCad locks, editor-local state, router exchanges, caches, or unexplained reports.

## Commits

Use lowercase Conventional Commit subjects, for example:

```text
feat: add lm555 led flasher reference design
fix: correct led polarity and timing network
docs: record single-sided routing constraints
chore: refine repository validation policy
```

Stage exact paths and inspect the cached diff before committing. Keep each commit focused on one accepted outcome.

The repository includes a versioned pre-commit hook and growth checker. Enable the hook once per clone:

```sh
git config core.hooksPath .githooks
```

Run the complete check before publishing:

```sh
python3 tools/pcbflow/repository/scripts/check_repository_growth.py --all-tracked --history --report-worktree
```

The growth checker defines the file-size, artifact and workspace limits. Keep reproducible sources as reviewable text, reader-facing binary documents under the owning design's `assets/`, and disposable data in temporary storage. Configure Git LFS before adding a required large binary.

## Review Checklist

- KiCad project files parse and share a matching project stem.
- Connectivity and polarity match the intended circuit.
- ERC and DRC results are current and documented.
- Footprints, board outline, placement, routing, and silkscreen have been visually inspected.
- No unresolved connection, unintended layer, via, private path, secret, or temporary artifact is included.
- Remaining warnings and engineering risks are disclosed.
