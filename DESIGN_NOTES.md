# Design Notes & Trade-offs

**Current approach**: Master DB with per-organization dynamic collections `org_<name>`.

**Pros**
- Clear isolation (collection per org)
- Easier backups/restores per org
- Simple to reason about

**Cons**
- Many collections can stress MongoDB's namespace and memory usage.
- Cross-org analytics is harder.
- Renaming requires migration (handled in code above but may be heavy).
- Harder to shard per-organization for large scale.

**Alternatives**
1. **Shared collections** with `org_id` field — preferred for large multi-tenant systems.
2. **Separate database per org** — good for enterprise customers requiring full isolation.
3. Use a dedicated multi-tenant DB layer or a managed SaaS DB.

