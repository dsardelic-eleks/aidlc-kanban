<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
- 2026-12-04T00:13:42Z — The local REST contract is owned by U2, while U1 owns the SQLite/shared persistence contract.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
- 2026-12-04T00:13:42Z — Synchronous REST was selected for a local monolith because it is simpler and sufficient for the 12-unit demonstration.

## Open questions
- 2026-12-04T00:13:42Z — None; implementation details remain in Code Generation.
