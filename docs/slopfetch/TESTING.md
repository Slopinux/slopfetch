# slopfetch tests

Shared rules, deadlines and quality gates: [TESTING.md](https://github.com/Slopinux/slopinux/blob/main/docs/TESTING.md). Statements that cite
STATUS.md for a result from before 2026-12-22 mean [STATUS-ARCHIVE.md](https://github.com/Slopinux/slopinux/blob/main/docs/STATUS-ARCHIVE.md).

- `make slopfetch-test` (part of `make check`) — 55 host checks for the second
  test program: `--help`, `--version`, an unknown option, plain/color output, a
  pipe defaulting to no color, pseudo-terminal default color, `NO_COLOR=1`,
  empty `NO_COLOR`, `--no-logo`, the last color flag, every field label, the
  original logo, the installed packages of a system and of a user in directories
  laid out as SPAM does it (`SLOPFETCH_SPAM_STATE`, `HOME`; short names, stored
  archives, an earlier generation and another profile do not count), `0` and
  `n/a`, `SLOPFETCH_OS_RELEASE` whitespace trimming and empty
  `PRETTY_NAME` fallback, non-ASCII bytes sanitized, bounded line lengths,
  control bytes from the environment sanitized and no escape byte in plain
  output. The binary is static and passes the ELF audit; the ad hoc live-repo
  QEMU install is recorded in STATUS.md and is not a committed suite.
- `tests/slopfetch/boot.sl`, in a booted Slopinux in QEMU (D-240) — the OS, kernel, shell and
  user lines, the packages in `/var/lib/spam` and in root's home, and status 2 for an unknown option. `make run-tests` runs it.
