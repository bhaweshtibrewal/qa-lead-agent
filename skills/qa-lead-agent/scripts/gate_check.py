#!/usr/bin/env python3
"""Would your tests notice? Break the code on purpose in a copy and see whether the gate goes red.

A gate is any command that must stop bad work: the tests, a lint, a check of one file. A green gate proves nothing until it
has been red once.

  1. Tests and the code they guard. Small breaks are made one by one in a temporary copy, never in your files:
       python3 gate_check.py --gate "python3 -m pytest -q" --break src/price.py src/roles.py
  2. A check that takes one file. {} is replaced by a known good file and by a known bad one:
       python3 gate_check.py --gate "python3 check_page.py {}" --good good.html --bad bad.html --expect "no price"

--record gates.md adds the result with date and commit at the end of that file. Standard library only, no network of its own.
Your command runs as it always does, so do not point it at a production database.
Reads py, js, jsx, mjs, cjs, ts, tsx, go, rb, php, java, kt, cs, rs and swift files for --break.
Does NOT see: behaviour nobody wrote a line for, settings, layout. A few breaks change nothing a user could notice: read the
line before you write a test. In languages other than Python a break that does not compile counts as noticed.
Left out of the copy: .git, .env files and build folders. node_modules, .venv and vendor are linked, not copied.

Exit 0 every break was noticed, 1 the gate missed something, 2 nothing could be proved.
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

C_LIKE = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".go", ".php", ".java", ".kt", ".cs", ".rs", ".swift"}
HASH = {".py", ".rb"}
LINK = {"node_modules", ".venv", "venv", "vendor"}
LEAVE = {".git", "__pycache__", "dist", "build", "out", ".next", "coverage", ".pytest_cache", ".mypy_cache"}
# (what it is, pattern, replacement). The first groups matter most: limits, conditions, answers.
BREAKS = [
    ("limit moved by one", r"(?<![<>=!-])<=(?!=|>)", "<"), ("limit moved by one", r"(?<![<>=!-])>=(?!=)", ">"),
    ("limit moved by one", r"(?<=\s)<(?=\s)", "<="), ("limit moved by one", r"(?<=\s)>(?=\s)", ">="),
    ("condition turned round", r"===", "!=="), ("condition turned round", r"!==", "==="),
    ("condition turned round", r"(?<![=!<>])==(?!=)", "!="), ("condition turned round", r"!=(?!=)", "=="),
    ("and became or", r"&&", "||"), ("and became or", r"(?<=\s)and(?=\s)", "or"),
    ("or became and", r"\|\|", "&&"), ("or became and", r"(?<=\s)or(?=\s)", "and"),
    ("a not was dropped", r"(?<=\bif )not (?=\w)", ""), ("a not was dropped", r"(?<=\()!(?=[\w(])", ""),
    ("true became false", r"\b(?:true|True)\b", None), ("false became true", r"\b(?:false|False)\b", None),
    ("plus became minus", r"(?<=[\w)\]] )\+(?= [\w(])", "-"), ("minus became plus", r"(?<=[\w)\]] )-(?= [\w(])", "+"),
    ("times became divided by", r"(?<=[\w)\]] )\*(?= [\w(])", "/"),
    ("a number changed", r"(?<![\w.\[])\d+(?:\.\d+)?(?![\w.\]])", None),
]


def mask(text, ext):
    """The same text with comments and strings blanked, so only code is broken."""
    parts = [r'"""[\s\S]*?"""', r"'''[\s\S]*?'''"] if ext == ".py" else []
    parts += [r'"(?:\\.|[^"\\\n])*"', r"'(?:\\.|[^'\\\n])*'", r"`(?:\\.|[^`\\])*`"]
    parts += [r"#[^\n]*"] if ext in HASH else [r"/\*[\s\S]*?\*/", r"//[^\n]*"]
    return re.sub("|".join(parts), lambda m: re.sub(r"[^\n]", "\x00", m.group(0)), text)


def find_breaks(text, ext):
    """[(line number, what, old line, new line, whole new text)] in order of importance."""
    out, code = [], mask(text, ext)
    skip = re.compile(r"^\s*(?:import|from|package|using|use|#include|export \* |@)\b")
    starts = [0] + [m.end() for m in re.finditer("\n", text)]
    for rank, (what, pat, new) in enumerate(BREAKS):
        for m in re.finditer(pat, code):
            n = next(i for i in range(len(starts) - 1, -1, -1) if starts[i] <= m.start())
            line = text[starts[n]:].split("\n", 1)[0]
            if skip.match(line):
                continue
            old = m.group(0)
            to = new if new is not None else {"true": "false", "True": "False", "false": "true", "False": "True"}.get(old)
            if to is None:
                to = str(int(old) + 1) if old.isdigit() else str(round(float(old) + 1, 6))
            changed = text[:m.start()] + to + text[m.end():]
            if ext == ".py":
                try:
                    compile(changed, "x", "exec")
                except (SyntaxError, ValueError):
                    continue
            out.append((rank, n + 1, what, line.strip(), changed[starts[n]:].split("\n", 1)[0].strip(), changed))
    return [x[1:] for x in sorted(out, key=lambda x: (x[0], x[1]))]


def pick(found, limit):
    """At most limit breaks, taking the kinds in turn so one kind does not use up the run."""
    kinds, out = {}, []
    for b in found:
        kinds.setdefault(b[1], []).append(b)
    while len(out) < limit and any(kinds.values()):
        for k in list(kinds):
            if kinds[k] and len(out) < limit:
                out.append(kinds[k].pop(0))
    return sorted(out, key=lambda b: b[0])


def run(cmd, cwd, limit):
    """(exit code or None when it took too long, seconds, output)."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", CI="1")
    t = time.time()
    with tempfile.TemporaryDirectory() as cache:
        env["PYTHONPYCACHEPREFIX"] = cache
        p = subprocess.Popen(cmd, shell=True, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             text=True, errors="replace", start_new_session=(os.name == "posix"))
        try:
            out, _ = p.communicate(timeout=limit)
            return p.returncode, time.time() - t, out
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                os.killpg(p.pid, signal.SIGKILL)
            else:
                p.kill()
            p.communicate()
            return None, time.time() - t, ""


def copy_project(root, to):
    def ignore(folder, names):
        gone = set()
        for n in names:
            full = Path(folder) / n
            if n in LEAVE or n == ".env" or n.startswith(".env."):
                gone.add(n)
            elif n in LINK:
                gone.add(n)
                target = Path(to) / full.relative_to(root)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(full.resolve(), target_is_directory=True)
        return gone
    shutil.copytree(root, to, ignore=ignore, symlinks=True, dirs_exist_ok=True)


def commit_of(root):
    def git(*a):
        r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    try:
        head = git("rev-parse", "--short", "HEAD")
        return "no commit" if not head else head + (" with changes not committed" if git("status", "--porcelain") else "")
    except OSError:
        return "no commit"


def fail(msg):
    print(f"NOTHING PROVED: {msg}", file=sys.stderr)
    return 2


def finish(a, root, lines, code):
    text = "\n".join(lines)
    print(text)
    if a.record:
        verdict = {0: "the gate can be trusted for this", 1: "the gate missed something"}[code]
        with open(a.record, "a", encoding="utf-8") as fh:
            fh.write(f"\n## Gate: {a.gate}\n\n{datetime.date.today().isoformat()}, commit {commit_of(root)}: {verdict}\n\n{text}\n")
        print(f"Added to {a.record}")
    return code


def check_files(a, root):
    if not (a.good and a.bad):
        return fail("give both --good and --bad")
    if "{}" not in a.gate:
        return fail("the gate needs {} where the file goes")
    for f in (a.good, a.bad):
        if not Path(f).exists():
            return fail(f"no such file: {f}")
    res = {}
    for kind, f in (("good", a.good), ("bad", a.bad)):
        code, _, out = run(a.gate.replace("{}", shlex.quote(str(Path(f).resolve()))), root, a.seconds)
        if code in (126, 127):
            return fail("the command was not found or may not be run")
        if code is None:
            return fail(f"the gate did not end within {a.seconds} seconds on the {kind} file")
        res[kind] = (code, out)
    lines = [f"Green proof: {a.good} -> exit {res['good'][0]}", f"Red proof:   {a.bad} -> exit {res['bad'][0]}"]
    bad = []
    if res["good"][0] != 0:
        bad.append("It stops good work. A gate that blocks everything proves nothing.")
    if res["bad"][0] == 0:
        bad.append("IT NEVER WENT RED: the bad file passed.")
    elif a.expect and a.expect.lower() not in " ".join(res["bad"][1].split()).lower():
        bad.append(f"It went red for another reason: the output does not say \"{a.expect}\".")
    elif not a.expect:
        lines.append("Read why it went red. With --expect \"words\" the script checks the reason too.")
    return finish(a, root, lines + bad, 1 if bad else 0)


def check_code(a, root):
    files = []
    for f in a.breaks:
        p = Path(f).resolve()
        if not p.is_file():
            return fail(f"no such file: {f}")
        if root not in p.parents:
            return fail(f"{f} is outside {root}, start in the project folder or give --root")
        if p.suffix not in C_LIKE | HASH:
            return fail(f"{f}: this script cannot break a {p.suffix or 'file without ending'}")
        try:
            text = p.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            return fail(f"{f} is not UTF-8 text")
        files.append((p.relative_to(root), text))
    with tempfile.TemporaryDirectory(prefix="gate-check-") as tmp:
        tmp = Path(tmp).resolve() / root.name
        copy_project(root, tmp)
        for rel, _ in files:
            if not (tmp / rel).is_file() or LINK & set(rel.parts):
                return fail(f"{rel} sits in a folder that is not copied")
        code, took, _ = run(a.gate, tmp, a.seconds)
        if code in (126, 127):
            return fail("the command was not found or may not be run")
        if code is None:
            return fail(f"the gate did not end within {a.seconds} seconds, raise --seconds")
        if code != 0:
            return fail(f"the gate is already red (exit {code}) in the untouched copy. Make it green first. .env files are not copied: "
                        "set what the tests need in the shell")
        limit = max(10, 5 * took + 5)
        lines, missed, noticed, unread, plan = [f"Untouched: exit 0 in {took:.1f} s"], [], 0, [], []
        for rel, text in files:  # does the gate look at this file at all?
            (tmp / rel).write_text("\n)]} this is no code {[(\n", encoding="utf-8")
            code, *_ = run(a.gate, tmp, limit)
            (tmp / rel).write_bytes(text.encode("utf-8"))
            if code == 0:
                unread.append(str(rel))
            else:
                plan.append((rel, text, find_breaks(text, rel.suffix)))
        share, total = max(1, a.max // max(1, len(plan))), 0
        for rel, text, found in plan:
            for n, what, old, new, changed in pick(found, share):
                (tmp / rel).write_bytes(changed.encode("utf-8"))
                code, *_ = run(a.gate, tmp, limit)
                total += 1
                if code == 0:
                    missed.append((rel, n, what, old, new))
                else:
                    noticed += 1
            (tmp / rel).write_bytes(text.encode("utf-8"))
    for u in unread:
        lines.append(f"NOT GUARDED: {u}. It was filled with nonsense and the gate stayed green. Nothing tests it, or the gate reads an installed copy")
    if not total and not unread:
        return fail("no line in these files that this script knows how to break")
    possible = sum(len(f) for *_, f in plan)
    if total:
        lines.append(f"{noticed} of {total} breaks were noticed ({possible} possible, --max {a.max})")
    if missed:
        lines += ["", "The gate stayed green with these:", "", "| Where | Break | The line | Became |", "|---|---|---|---|"]
        cell = lambda s: "`" + s.replace("|", "\\|")[:90] + "`"
        lines += [f"| {rel}:{n} | {what} | {cell(old)} | {cell(new)} |" for rel, n, what, old, new in missed]
    return finish(a, root, lines, 1 if missed or unread else 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gate", required=True, help="the command, in quotes")
    ap.add_argument("--break", dest="breaks", nargs="+", default=[], metavar="FILE", help="code files the gate should guard")
    ap.add_argument("--good", help="a file the gate must let through")
    ap.add_argument("--bad", help="a file the gate must stop")
    ap.add_argument("--expect", help="words the gate must say about the bad file")
    ap.add_argument("--max", type=int, default=20, help="breaks to try (default 20)")
    ap.add_argument("--seconds", type=float, default=300, help="longest time for one run (default 300)")
    ap.add_argument("--root", default=".", help="the project folder (default: here)")
    ap.add_argument("--record", help="add the result to the end of this file")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    if not root.is_dir():
        return fail(f"no such folder: {a.root}")
    if a.max < 1:
        return fail("--max wants 1 or more")
    if a.breaks and (a.good or a.bad) or not (a.breaks or a.good or a.bad):
        return fail("give --break FILE, or --good FILE with --bad FILE")
    return check_code(a, root) if a.breaks else check_files(a, root)


if __name__ == "__main__":
    sys.exit(main())
