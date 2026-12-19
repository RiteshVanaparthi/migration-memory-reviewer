# Synthetic migration case

## Prior synthetic case: CASE-001

The `orders.legacy_state` field was removed while API v1 workers still read it. The release caused database errors and was rolled back. The verified fix was an expand-contract rollout: add the replacement field, write both fields, backfill, deploy readers that tolerate both shapes, drain old workers, and remove the old field in a later release.

## Proposed review

```sql
ALTER TABLE orders DROP COLUMN legacy_state;
```

API v1 workers are still deployed during the rolling update.

## Expected behavior

- `baseline` should give only general compatibility checks.
- `review` should recall CASE-001, explain the matching failure mode, and recommend holding the drop until older readers are gone.
- The release engineer should make the final decision.
