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

- Validate paths early. Overwrite and move destinations are a regular file or absent (never a directory, symlink, or reparse point), checked at the full promotion path length including the temp suffix.
- Promote by writing a temp file and replacing atomically; cross-volume promotion is non-atomic and records its own completion witness. Each promoted item returns its own terminal outcome, and production artifacts are updated at their declared path, never through a copy.
- Write state machine: INIT, VALIDATED, COMMIT_READY, COMMITTING, CLEANING, DONE, with failures FAILED_VALIDATION, FAILED_COMMIT, FAILED_CLEANUP. Validation is side-effect free and no write precedes VALIDATED; a failure after writes begin records FAILED_COMMIT and what was written, then cleans up boundedly in `finally`.
- Recovery is kept until the owner-declared commit witness passes; a failed commit leaves the original recoverable. Temp artifacts are removed in `finally`, and removal failure is `FAILED_CLEANUP`.
