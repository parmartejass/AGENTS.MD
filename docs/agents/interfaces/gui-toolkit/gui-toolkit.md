---
doc_type: reference
ssot_owner: docs/agents/interfaces/gui-toolkit/gui-toolkit.md
update_trigger: GUI threading, queue drain, or cancellation mechanics change
---

# GUI Toolkit

Jurisdiction: UI-thread safety, worker/queue threading mechanics, and cancellation mechanics.

```yaml
baseline:
  interface: the toolkit's native main-thread scheduler and queue drain
  pattern: "worker posts to a bounded queue; one owned self-rescheduling after() drain consumes it; cancel event observed; drain id cancelled on destroy; no joins and no blocking sleeps on the UI thread"
  reason: "the event loop is the only execution context that owns the widget tree; cross-thread toolkit calls fail when the loop is not dispatching, and marshalling wrappers only re-enter this same scheduler"
  exception: none without a recorded supersession naming the verified gap
```

- The UI thread never blocks on long work or joins, never calls external systems, and is the only thread that updates widgets, using only drained queue messages.
- Workers post bounded, coalesced progress, results, errors, cancellation state, and report pointers to the queue, and observe a cancel event through interruptible `Event.wait(timeout)` (never `time.sleep` in cancellable loops).
- The drain callback reschedules itself through `after(...)`, stores the identifier, and cancels it on window destroy; `after(ms)` without a callback is prohibited.
- Stop and close handlers set the cancel event and return immediately; worker joins run off the UI thread on shutdown with a bounded timeout and a recorded result. Shipping without cancellation is prohibited.
- Scaffold: worker mechanism, queue message schema, queue bounds and backpressure, drain interval and destroy cancellation, stop mechanism, interruptible waits, and worker bounds with cleanup on cancel.
