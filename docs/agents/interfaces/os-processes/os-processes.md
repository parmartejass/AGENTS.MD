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

- Every lifecycle and cleanup wait MUST be time-bounded under the declared contract, and cleanup MUST run in a context manager or `finally`.
- Subprocesses MUST bound captured output; a timeout or non-zero exit MUST return an explicit failed outcome, and an expired bound MUST kill and then reap the child (a timeout path without reaping is prohibited); `shell=True` is prohibited, launching a validated executable with an argument list.
- Owned processes MUST be identified by PID plus start time captured before first use, with liveness and termination checks using that identity, and placed in their containment object at creation (on Windows created suspended and assigned to the job before resuming); `CREATE_NEW_PROCESS_GROUP` MUST NOT be recorded as containment.
- Exit MUST be verified after a graceful stop; forced termination is permitted only after verified graceful-stop failure and MUST target only the containment object holding the validated owned PID, within a bounded timeout. Killing processes by kind or without recorded ownership is prohibited; unprovable ownership returns `FAILED` or `SKIPPED + reason`.
- Required witnesses: `owned_pid`, `pid_before`/`pid_after`, `contained_children_after` (zero), `forced_termination_used` with reason, and `cleanup_result` (success or `FAILED_CLEANUP`).
