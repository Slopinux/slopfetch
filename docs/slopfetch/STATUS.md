# slopfetch status

Only verified facts, current state only: replace outdated text, do not add a log
(AGENTS.md §2). Older evidence: [STATUS-ARCHIVE.md](https://github.com/Slopinux/slopinux/blob/main/docs/STATUS-ARCHIVE.md).

## In progress

| Agent / model | Since | Task |
|---|---|---|

## State

### slopfetch

- **State:** UNIT-TESTED
- **Implemented:** C17 system-information tool: original logo, OS/Host/Kernel/Uptime/Packages/Shell/User/Memory/CPU/Disk/Terminal, color and flags; `SLOPFETCH_OS_RELEASE` test seam and trim-before-unquote os-release parsing
- **Release:** 0.1.5, tag `v0.1.5`, published in the SPAM channels `dev` and `extra` on 2026-12-29 as a package and as a recipe
- **Missing:** a committed QEMU suite of the package's installation (it is ad hoc); no GPU/resolution/JSON; a committed test that compares the package count with a real `spam list` (it is ad hoc)
- **Builds:** ok 2026-12-29 with `sdk-4` (ELF audit)
- **Tests:** host `slopfetch-test` 55 checks (PTY color, `NO_COLOR` empty/non-empty, os-release trimming/empty fallback, installed packages, non-ASCII sanitization); `make check`, `make run-tests` and `make release` PASS 2026-12-29. 0.1.4 from `dev` in QEMU, by an ordinary user, PASS 2026-12-29: update from 0.1.3, rollback, and a build from the published recipe with `slopcc` 0.1.2. 0.1.4 from `extra`, installed there and built from its recipe with `slopcc` from `dev`, PASS 2026-12-29. In ten states of a real SPAM the count was that of `spam list`, PASS 2026-12-29
- **Known problems:** `/proc`/`statfs` Linux only; values are those of the running host

## Known issues

None recorded besides *Known problems* above.

## Next tasks

1. The release 0.1.6. Its recipe takes the C library from the package `sloplibc`, and it is made with
   SDK 5 ([D-288](https://github.com/Slopinux/slopinux/blob/main/docs/DECISIONS.md)). An owner sets the tag, signs the package and
   publishes it in `dev` and `extra`, which have 0.1.5.
2. Add a committed QEMU suite of an installation with SPAM if the owners want one.
