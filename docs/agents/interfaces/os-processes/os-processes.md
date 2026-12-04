---
doc_type: reference
ssot_owner: docs/agents/interfaces/os-processes/os-processes.md
update_trigger: subprocess bounds, owned-process lifecycle, or termination constraints change
---

# OS Processes

Jurisdiction: subprocess bounds, owned-process lifecycle, containment-scoped termination, and terminal cleanup outcomes.

```yaml
baseline:
  interface: "the operating system's process API used directly, with OS containment per owned process at creation: a Windows job object with kill-on-job-close or a POSIX session or process group"
  pattern: "own what you start, contain it at creation, identify it by PID plus start time, bounded waits, verified exit, containment-scoped forced termination only after verified graceful-stop failure, cleanup in finally, terminal cleanup outcome"
  reason: "the process table is the only authority on what is running, and only the OS containment object covers descendants; a PID kill reaps one process and orphans its tree"
  exception: "PID-scoped termination alone only where the platform provides no containment object, Recorded with the orphan risk accepted"
```

- Every lifecycle and cleanup wait is time-bounded under the declared contract, and cleanup runs in a context manager or `finally`.
- Subprocesses: bounded captured output; a timeout or non-zero exit returns an explicit failed outcome; an expired bound kills and then reaps the child. `shell=True` is prohibited for owned processes; launch a validated executable path with an argument list.
- Owned processes are identified by PID plus start time captured before first use and placed in their containment object at creation (on Windows created suspended and assigned to the job before resuming); `CREATE_NEW_PROCESS_GROUP` is not containment.
- Verify exit after a graceful stop. Forced termination targets only the containment object holding the validated owned PID, within a bounded timeout, after verified graceful-stop failure. Killing all processes of a kind, or attached or user-owned processes without recorded ownership, is prohibited; unprovable ownership returns `FAILED` or `SKIPPED + reason`.
- Witnesses: `owned_pid`, `pid_before` and `pid_after` (PID plus start time), `contained_children_before` and `contained_children_after` (must be zero), `forced_termination_used` with reason, and `cleanup_result` (success or `FAILED_CLEANUP`).
