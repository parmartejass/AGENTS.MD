# AGENTS.MD

My agent rules: [`AGENTS.md`](AGENTS.md). Every repo imports this pack as `.governance/`.

## Import

```powershell
git submodule add -b main https://github.com/parmartejass/AGENTS.MD.git .governance
git -C .governance pull --ff-only origin main   # update the pack
git add .governance; if ($?) { git commit -m "Update governance pack" }
git submodule update --init --recursive         # after a plain clone
```

The importing repo's root `AGENTS.md` and `CLAUDE.md` contain `@.governance/AGENTS.md`.

## Layout

- `settings/`: shared Claude, Codex, Cursor and MCP configs to copy into a project.
- `X-Bookmarks Import/`: X bookmark export and the `x-research` skill; packaging deferred until its next non-trivial change.
- Full pre-consolidation pack: commit `99c1de4`.

## Checks

- `python3 -B -m unittest discover -s "X-Bookmarks Import/skills/x-research/scripts" -p "test*.py"`
