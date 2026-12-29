#!/usr/bin/env python3
"""Host tests for slopfetch: flags, bounded output, labels, color and package count."""

import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(os.environ.get("BUILD", ROOT / "build")).resolve()
BINARY = BUILD / "bin" / "slopfetch"
WORK = BUILD / "test" / "slopfetch"
failures = 0
checks = 0


def check(name, condition, detail=""):
    global failures, checks
    checks += 1
    if condition:
        print(f"slopfetch-test: PASS: {name}")
    else:
        failures += 1
        print(f"slopfetch-test: FAIL: {name}{': ' + detail if detail else ''}",
              file=sys.stderr)


def make_env(overrides=None):
    value = dict(os.environ)
    value.pop("NO_COLOR", None)
    value.pop("SLOPFETCH_OS_RELEASE", None)
    value.pop("SLOPFETCH_SPAM_STATE", None)
    value.update(overrides or {})
    return value


def run(args, env=None):
    return subprocess.run([str(BINARY), *args], capture_output=True, timeout=20,
                          env=make_env(env))


def run_tty(args, env=None):
    master, slave = pty.openpty()
    try:
        process = subprocess.Popen([str(BINARY), *args],
                                   stdin=subprocess.DEVNULL, stdout=slave,
                                   stderr=subprocess.PIPE, env=make_env(env))
        os.close(slave)
        slave = None
        output = bytearray()
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 0.1)
            if ready:
                try:
                    chunk = os.read(master, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                output.extend(chunk)
            elif process.poll() is not None:
                break
        process.wait(timeout=5)
        error = process.stderr.read()
        process.stderr.close()
        return process.returncode, bytes(output), error
    finally:
        if slave is not None:
            os.close(slave)
        os.close(master)


def make_state(state, *exact, links=(), profile="default"):
    """A profile below one of SPAM's state directories, as SPAM lays it out: a directory for
    every installed version, links for the short names."""
    aliases = state / "profiles" / profile / "generations" / "g-1" / "aliases"
    aliases.mkdir(parents=True)
    for name in exact:
        (aliases / name).mkdir()
    for name, target in links:
        (aliases / name).symlink_to(target)
    (state / "profiles" / profile / "current").symlink_to("generations/g-1")
    return aliases


def main() -> int:
    if not BINARY.exists():
        print(f"slopfetch-test: missing {BINARY}", file=sys.stderr)
        return 1
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True, mode=0o700)
    home = WORK / "home"
    state = WORK / "state"
    home.mkdir(mode=0o700)
    # Three installed versions of two packages. Nothing else there is an installed package: the
    # short names, a file, stored archives, an earlier generation and another profile.
    aliases = make_state(state, "tool@1.0.0", "tool@2.1.0", "empty@0.1.0", links=[
        ("tool", "tool@2.1.0"), ("tool@1", "tool@1.0.0"), ("tool@2", "tool@2.1.0"),
        ("tool@2.1", "tool@2.1.0"), ("empty", "empty@0.1.0"), ("empty@0", "empty@0.1.0")])
    (aliases / "tool@2.1.0" / "bin").mkdir()
    (aliases / "file@1.0.0").write_text("")
    for digit in "0123456789":
        (state / "store" / (digit * 64)).mkdir(parents=True)
    for name in ("old@1.0.0", "old@1.1.0"):
        (state / "profiles" / "default" / "generations" / "g-0" / "aliases" / name).mkdir(parents=True)
    make_state(state, "other@1.0.0", profile="work")

    result = run(["--version"])
    check("--version exits 0", result.returncode == 0, result.stderr.decode())
    check("--version text", result.stdout == b"slopfetch 0.1.5\n", result.stdout)

    result = run(["--help"])
    text = result.stdout.decode(errors="replace")
    check("--help exits 0", result.returncode == 0)
    for option in ("--color", "--no-color", "--no-logo", "--help", "--version"):
        check(f"--help names {option}", option in text, text)

    result = run(["--not-an-option"])
    check("unknown option exits 2", result.returncode == 2, result.stderr.decode())
    check("unknown option is named", b"--not-an-option" in result.stderr,
          result.stderr.decode())

    env = {
        "HOME": str(home),
        "SHELL": "/bin/test-shell",
        "TERM": "slop-test-term",
        "SLOPFETCH_SPAM_STATE": str(state),
    }
    result = run(["--no-color"], env)
    out = result.stdout.decode(errors="replace")
    check("plain output exits 0", result.returncode == 0, result.stderr.decode())
    check("plain output has no escape byte", "\x1b" not in out, repr(out[:200]))
    for label in ("OS", "Host", "Kernel", "Uptime", "Packages", "Shell",
                  "User", "Memory", "CPU", "Disk", "Terminal"):
        check(f"plain output has {label}", label + ":" in out, out)
    check("logo is printed", "SLOPINUX" in out and "o o" in out, out)
    check("shell comes from the environment", "Shell: /bin/test-shell" in out, out)
    check("terminal comes from the environment", "Terminal: slop-test-term" in out, out)
    check("installed versions are counted", "Packages: 3" in out.splitlines()[4], out)
    check("kernel is non-empty", not any(line == "Kernel: " for line in out.splitlines()), out)
    check("user is non-empty", not any(line == "User: " for line in out.splitlines()), out)
    check("cpu is non-empty", not any(line == "CPU: " for line in out.splitlines()), out)
    check("memory is MiB or n/a", "Memory: " in out and (
        "MiB" in out or "Memory: n/a" in out), out)
    check("disk is GiB/MiB or n/a", "Disk: " in out and (
        "GiB" in out or "MiB" in out or "Disk: n/a" in out), out)
    check("lines are bounded", all(len(line) < 400 for line in out.splitlines()), out)

    result = run(["--no-color"], dict(env, TERM="slop\x1bterm", SHELL="/bin/\x1bshell"))
    text = result.stdout.decode(errors="replace")
    check("control bytes from the environment are sanitized",
          "\x1b" not in text and "slop?term" in text and "/bin/?shell" in text,
          repr(text[:200]))

    result = run(["--no-color"], dict(env, TERM="slop-\u00b5"))
    text = result.stdout.decode(errors="replace")
    check("non-ASCII bytes are replaced with ?", "Terminal: slop-??" in text,
          repr(text[:200]))

    os_release = WORK / "os-release"
    os_release.write_bytes(b'PRETTY_NAME="Test Slop" \r\nNAME=Fallback\n')
    result = run(["--no-color"], dict(env, SLOPFETCH_OS_RELEASE=str(os_release)))
    text = result.stdout.decode(errors="replace")
    check("os-release trims whitespace before unquoting", "OS: Test Slop" in text, text)
    os_release.write_bytes(b'PRETTY_NAME=""\nNAME=Fallback Name\n')
    result = run(["--no-color"], dict(env, SLOPFETCH_OS_RELEASE=str(os_release)))
    text = result.stdout.decode(errors="replace")
    check("an empty PRETTY_NAME falls back to NAME", "OS: Fallback Name" in text, text)

    result = run(["--no-color", "--no-logo"], env)
    text = result.stdout.decode(errors="replace")
    check("--no-logo exits 0", result.returncode == 0, result.stderr.decode())
    check("--no-logo drops the logo", "SLOPINUX" not in text and text.startswith("OS:"), text)

    result = run(["--color"], env)
    text = result.stdout.decode(errors="replace")
    check("--color exits 0", result.returncode == 0, result.stderr.decode())
    check("--color emits ANSI", "\x1b[" in text and "SLOPINUX" in text, repr(text[:200]))

    result = run([], env)
    text = result.stdout.decode(errors="replace")
    check("a pipe defaults to no color", "\x1b" not in text, repr(text[:200]))

    code, raw, error = run_tty([], env)
    check("a terminal defaults to color",
          code == 0 and b"\x1b[" in raw and b"SLOPINUX" in raw, repr(raw[:200]))
    code, raw, error = run_tty([], dict(env, NO_COLOR="1"))
    check("NO_COLOR=1 disables color on a terminal",
          code == 0 and b"\x1b" not in raw, repr(raw[:200]))
    code, raw, error = run_tty([], dict(env, NO_COLOR=""))
    check("an empty NO_COLOR keeps color on a terminal",
          code == 0 and b"\x1b[" in raw, repr(raw[:200]))

    result = run(["--color", "--no-color"], env)
    text = result.stdout.decode(errors="replace")
    check("the last color flag wins", "\x1b" not in text, repr(text[:200]))

    def packages(name, expected, system, user):
        result = run(["--no-logo"], dict(env, SLOPFETCH_SPAM_STATE=str(system), HOME=str(user)))
        text = result.stdout.decode(errors="replace")
        check(name, result.returncode == 0 and f"Packages: {expected}" in text.splitlines(), text)

    absent = WORK / "absent"
    own, fresh, broken = WORK / "own", WORK / "fresh", WORK / "broken"
    make_state(own / ".local/share/spam", "mine@1.0.0", "tool@1.0.0", links=[("mine", "mine@1.0.0")])
    # Used, but nothing was ever installed: `spam repo add` makes such a directory.
    (fresh / ".local/share/spam/repositories").mkdir(parents=True)
    make_state(broken / ".local/share/spam").rmdir()
    packages("no SPAM directory at all is n/a", "n/a", absent, home)
    packages("only the user's packages", "2", absent, own)
    packages("the system's packages and the user's", "5", state, own)
    packages("SPAM without any package is 0", "0", absent, fresh)
    packages("a user without a package does not hide the system's", "3", state, fresh)
    packages("nor does a home that is no directory", "3", state, "/dev/null")
    packages("a directory that cannot be read is n/a", "n/a", state, broken)
    packages("the same for the system's", "n/a", broken / ".local/share/spam", own)
    packages("a home that is too long is n/a", "n/a", state, "/" + "h" * 600)

    print(f"slopfetch-test: {checks - failures} of {checks} checks passed")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
