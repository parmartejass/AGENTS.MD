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

- The UI thread MUST NOT block on long work or joins or call external systems, and MUST be the only thread that updates widgets, using only drained queue messages.
- Workers MUST post bounded, coalesced status, progress, results, and errors to the queue without blocking, and MUST observe a cancel event through interruptible `Event.wait(timeout)`, never `time.sleep`.
- The drain callback MUST reschedule itself through `after(...)`, store the identifier, and cancel it on window destroy; `after(ms)` without a callback is prohibited.
- Stop and close handlers MUST set the cancel event and return immediately; worker joins MUST run off the UI thread on shutdown with a bounded timeout and a recorded result. Shipping without cancellation is prohibited.
- Required scaffold: worker mechanism, queue schema and bounds, drain interval and destroy cancellation, stop mechanism, and cleanup on cancel.
