# Unit of Work Dependency

## Dependency DAG

```yaml
units:
  - name: u1-backend-foundation
    kind: service
    depends_on: []
  - name: u2-lifecycle-and-approvals
    kind: service
    depends_on: [u1-backend-foundation]
  - name: u3-react-kanban-ui
    kind: ui
    depends_on: [u2-lifecycle-and-approvals]
```

## Integration Points

- U1 and U2 share REST and SQLite models: U2 requires U1 persistence interfaces and local schema.
- U2 exposes lifecycle, approval, history, and unit operations to U3 through HTTP contracts.
- U3 depends on U2's REST contract and does not implement lifecycle validation as an authority.

## Parallel Opportunities

No independent parallel batch is available for the initial delivery: U2 requires U1 code/tests, and U3 requires U2 API behavior.

## Integrated Slice

The dependency topology makes U1 the foundation, U2 the first real lifecycle slice, and U3 the final runnable board. U2 cannot be completed independently of U1, while U1 may be verified by storage and startup tests before U2 begins.
