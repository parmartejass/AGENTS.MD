---
doc_type: reference
ssot_owner: docs/agents/interfaces/filesystem/filesystem.md
update_trigger: file handling, path validation, or write-commit constraints change
---

# Filesystem

Jurisdiction: direct filesystem operations, path and destination validation, and the write state machine with two-phase commit.

```yaml
baseline:
  interface: direct filesystem operations with validated paths and atomic replace
  pattern: "two-phase commit: side-effect-free validation, temp file in the destination directory, flush and fsync before promotion, same-volume atomic replace, bounded retry on transient sharing violation, cleanup in finally, per-item terminal outcome"
  reason: "rename atomicity and write durability are separate guarantees from separate calls; every write effect stays visible to the two-phase commit, and wrappers hide one of the two"
  exception: platform APIs only for a recorded capability gap
```

- Paths MUST be validated early; overwrite and move destinations MUST be a regular file or absent (never a directory, symlink, or reparse point), checked at the full promotion path length including the temp suffix.
- Promotion MUST write a temp file and replace atomically; cross-volume promotion is non-atomic and MUST record its own witness. Each item MUST return its own terminal outcome, and production artifacts MUST be updated at their declared authoritative path; a copy is a verification input only.
- Write state machine: INIT, VALIDATED, COMMIT_READY, COMMITTING, CLEANING, DONE, with failures FAILED_VALIDATION, FAILED_COMMIT, FAILED_CLEANUP. Validation MUST be side-effect free and no write may precede VALIDATED; a failure after writes begin MUST record FAILED_COMMIT and what was written, then clean up boundedly in `finally`.
- Recovery MUST be kept until the owner-declared commit witness passes; a failed or interrupted commit MUST leave the original recoverable and record the commit failure. Temp artifacts MUST be removed in `finally`, and removal failure is `FAILED_CLEANUP`.
