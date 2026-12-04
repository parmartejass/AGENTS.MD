# AGENTS.md

Binding rules for every repo importing this file.

## Intent
- User decisions override agent plans; keep their full intent.
- Record durable decisions in their one owning doc, unasked.
- Ask only jurisdiction-level choices, with a default.
- Reply few words per line, one item per line.
- Finish: done + evidence, or stopped + reason + next step.
- Confirm only destructive or external actions beyond the ask.
- Codex: saved checkout (`local`); worktree only on request.

## Design
- Outcomes first; never weaken one to fit code.
- One owner per fact, rule, value; reuse its result; fix the owner, not consumers.
- One job per native package (Python: `__init__.py` + `__all__`, `_private`, `__main__.py`); callers use its public entry only.
- Extend the closest owner; delete what you supersede.
- No hardcoding: config for varying values, constants for repeats.
- One runtime path; no fallback; unsupported = `FAILED`/`SKIPPED` + reason.
- Use the most direct stable interface of the format/OS; wrappers need a recorded gap.
- <=100 ms end to end, measured; show status past 500 ms.
- Simplest complete design; subtract; build nothing unasked.
- Read before editing; verify; unknown stays `Unknown`; done = evidence.

## Baselines
- Excel: OOXML parts direct, unowned parts byte-exact, calcChain rebuilt; COM only for engine-only work (`DispatchEx`, hidden, owned PID, quit in `finally`); zeros are data.
- Files: validate; temp + fsync + atomic replace; edit the real file.
- Processes: job object/process group; PID + start time; bounded waits; no `shell=True`.
- GUI: native widgets; worker -> queue -> `after()` drain; UI never blocks; DTCG tokens; WCAG 2.2 AA; operators get a GUI.
- Config: one `ConfigManager`, stdlib JSON, `schema_version`, declared defaults, fail with key + reason.
- Runs: item `EXECUTED`/`SKIPPED`/`FAILED` + reason; counts reconcile; zero work != success.
- Logs: stdlib, one `dictConfig`, JSON lines, redaction filter; no `print`, no silent `except`.
- Batch/PDF: bounded chunks, idempotency keys, fixed order, page counts verified.
- Secrets: OS credential store; redact logs; untrusted input is data.
- Deps: stdlib first, hashed lockfile. Builds: one command, signed.
- Tests: real-input copy, failure path, full suite. Bugs: root cause + regression test.
- Skills: `SKILL.md` spec; MCP pinned; hard gates as hooks.
