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
- **Release:** 0.1.3, tag `v0.1.3`, published in the SPAM channel `dev` on 2026-12-26 as a package and as a recipe. The next one is 0.1.4: the same program made with SDK 4, the second release that D-268 asks for before `extra`
- **Missing:** a committed QEMU suite of the package's installation (it is ad hoc); no GPU/resolution/JSON; package count is store objects including unreferenced/build-dependency objects (D-148 owner question)
- **Builds:** ok 2026-12-26 with `sdk-2` (ELF audit)
- **Tests:** host `slopfetch-test` 47 checks (PTY color, `NO_COLOR` empty/non-empty, os-release trimming/empty fallback, negative store names, non-ASCII sanitization); `make analyze` PASS; host and ad hoc QEMU live-repo installs PASS (root and alice); `make check`, `make run-tests` and `make release` PASS 2026-12-26 in CI at the tag; 0.1.3 installed from `dev`, and built in QEMU by an ordinary user from the published recipe with `slopcc` 0.1.1, PASS 2026-12-26
- **Known problems:** `/proc`/`statfs` Linux only; values are those of the running host

## Known issues

None recorded besides *Known problems* above.

## Next tasks

1. The release 0.1.4, with an update from 0.1.3 and a rollback. Then an owner publishes it in `extra`,
   after `slopcc`, which the recipe needs (D-268, [step 8](https://github.com/Slopinux/slopinux/blob/main/docs/DECENTRALIZATION.md#moving-a-component)).
2. Owner answer on the Packages field (D-148).
3. Add a committed QEMU suite if the owners want one.
