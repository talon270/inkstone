# Inkstone — suggestions

Written 2026-10-19, against commit `50f3878` (28 Aug) plus 40 uncommitted
files.
Method: headless Chromium on `inkstone.html` via `file://`, light and dark,
at 390, 1440 and 1920 px, with a click-through. The service worker run on one
local origin next to `vis`. A read of `load()`, the unreadable-save banner and
the import/undo path. `PLAN-audit.md` (24 Sep, implemented) was read so as not
to repeat it.

**One fix applied in this pass (A1). Everything else is a suggestion and is
not implemented.** Backup: `sw.backup-20261019-053918.js`.

## Result

Zero page errors and console errors, both themes, all three widths. No
sideways scroll at 390 px. Inkstone is the reference implementation for two
guards the sibling apps lack. An unreadable save is copied aside, and a banner
offers Download and Dismiss. An import keeps the replaced state for **Undo
last import**. Filin got the first one ported today.

## Part A — findings, ranked

### A1 · BUG (high): the service worker deleted every other app's offline cache — FIXED

The site is live at `talon270.github.io/inkstone/`, the same origin as vis,
Study, Docket, attendance-budget, epok, filin, shirorekha and fowler, which
share one CacheStorage. On activate, `sw.js` deleted every cache except
`inkstone-v3`. Reproduced with one of the apps carrying the same filter: `vis`
opened offline afterwards returns 504 "Offline, and this file was never
cached."
**Fix (applied):** delete only names starting `inkstone-`. That is one line
plus a comment. Checked on one local origin: `vis-shell-3` survives, a planted
`inkstone-stale-old` is deleted, and `inkstone-v3` installs.

### A2 · DESIGN RISK (medium, unconfirmed here): a second open tab can erase the first's progress — FIXED (evening)

**Fix (applied, evening):** a `storage` listener adopts the other tab's copy
without repainting, so the card on screen keeps its place and the next
navigation shows the adopted data. Two-tab probe, marker written by tab A then
stale tab B saves: marker lost before, kept after. Backup suffix
`backup-20261019-183015`. Same fix went into Filin, inven, manifest, quant and
CS (`python`, `r`, `c`, `cuolingo`).

There is no `storage` listener. Same shape as Study and Ledger, where it was
reproduced (1 → 0) and fixed. **Suggested fix:** on `storage` for this key,
re-run the `load()` body, then `refresh()`. Not applied, because a refresh
mid-review would reset the card.

### A3 · DESIGN RISK (medium): 40 files have been uncommitted since 28 Aug

That includes `PLAN-mandarin.md`, the README and the audit's implementation.
`git stash` or a commit is cheap insurance. This is not a code fault.
