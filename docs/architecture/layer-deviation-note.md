# Architecture Layer Deviation

The `tools/check_layers.py` run recorded for the planned `v1.0.2` documentation release checked 42 files and reported one violation:

- `src/views/hotlines_view.py` imports `data.hotlines` directly, bypassing the ViewModel layer.

All other files follow the intended dependency rules:

- Views depend only on ViewModels.
- ViewModels may depend on data and services.
- Data and services do not depend on other application layers.

The Hotlines screen displays a static list of emergency contacts and contains no business logic. The team accepted this as a low-risk deviation because the source code was frozen on December 8, 2026.

**Disposition:** Deferred technical debt.

**Planned correction:** Introduce a `HotlinesViewModel` and route hotline data access through it in a future release.

**Tracking issue:** Self-review issue #29.

**Evidence:** `docs/evidence/check_layers.txt`.
