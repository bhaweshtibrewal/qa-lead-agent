"""gate_check.py: it finds the weak test, never touches the project and never calls an unproved gate good."""
import pathlib
import subprocess
import sys
import tempfile

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skills" / "qa-lead-agent"
SCRIPT = SKILL / "scripts" / "gate_check.py"
PY = f'"{sys.executable}"'
sys.path.insert(0, str(SCRIPT.parent))
import gate_check as g  # noqa: E402


def run(files, *args):
    """(code, output, files afterwards) of the script in a small project."""
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        for n, body in files.items():
            (d / n).parent.mkdir(parents=True, exist_ok=True)
            (d / n).write_bytes(body if isinstance(body, bytes) else body.encode())
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, cwd=d, timeout=120)
        assert "Traceback" not in r.stderr, r.stderr
        after = {str(p.relative_to(d)): p.read_bytes() for p in d.rglob("*") if p.is_file()}
        return r.returncode, r.stdout + r.stderr, after


LIMIT = "def ok(n):\n    return n >= 18\n"


def test_weak_test_is_found_and_the_strong_one_passes():
    weak = {"a.py": LIMIT, "t.py": "from a import ok\nassert ok(30) and not ok(3)\n"}
    code, out, after = run(weak, "--gate", f"{PY} t.py", "--break", "a.py")
    assert code == 1 and "| a.py:2 | limit moved by one | `return n >= 18` | `return n > 18` |" in out, out
    assert after == {k: v.encode() for k, v in weak.items()}  # the project is untouched
    strong = {**weak, "t.py": "from a import ok\nassert ok(18) and not ok(17)\n"}
    code, out, _ = run(strong, "--gate", f"{PY} t.py", "--break", "a.py")
    assert code == 0 and "2 of 2 breaks were noticed" in out, out


def test_a_file_no_test_reads_is_named():
    code, out, _ = run({"a.py": LIMIT, "b.py": LIMIT, "t.py": "from a import ok\nassert ok(18) and not ok(17)\n"},
                       "--gate", f"{PY} t.py", "--break", "a.py", "b.py")
    assert code == 1 and "NOT GUARDED: b.py" in out


def test_nothing_proved_is_exit_2():
    p = {"a.py": LIMIT, "t.py": "import sys; sys.exit(1)", "empty.py": "", "x.csv": 'a,"b, c",1,234.50', "bad.py": b"\xff\xfe"}
    for args, word in ((["--gate", f"{PY} t.py", "--break", "a.py"], "already red"),
                       (["--gate", "no-such-command-here", "--break", "a.py"], "not found"),
                       (["--gate", f"{PY} -c 1", "--break", "nowhere.py"], "no such file"),
                       (["--gate", f"{PY} -c 1", "--break", "x.csv"], "cannot break a .csv"),
                       (["--gate", f"{PY} -c 1", "--break", "bad.py"], "not UTF-8"),
                       (["--gate", f"{PY} -c 1"], "give --break"),
                       (["--gate", f"{PY} -c 1", "--good", "a.py"], "both"),
                       (["--gate", f"{PY} -c 1", "--good", "a.py", "--bad", "t.py"], "needs {}"),
                       (["--gate", f'{PY} -c "import time; time.sleep(9)"', "--break", "a.py", "--seconds", "1"], "did not end")):
        code, out, _ = run(p, *args)
        assert code == 2 and "NOTHING PROVED" in out and word in out, (args, out)
    code, out, _ = run({"empty.py": "", "t.py": "import empty"}, "--gate", f"{PY} t.py", "--break", "empty.py")
    assert code == 2 and "no line" in out


def test_good_and_bad_file():
    gate = "import sys; t = open(sys.argv[1]).read(); print('no price' if 'euro' not in t else 'fine'); sys.exit('euro' not in t)"
    p = {"gate.py": gate, "good file.html": "35 euros, 1,234.50", "bad.html": "price on request", "never.py": "print('ok')", "always.py": "import sys; sys.exit(3)"}
    base = ["--good", "good file.html", "--bad", "bad.html"]
    code, out, after = run(p, "--gate", f"{PY} gate.py {{}}", *base, "--expect", "No price", "--record", "gates.md")
    assert code == 0 and "can be trusted" in after["gates.md"].decode() and "Red proof" in out, out
    assert "another reason" in run(p, "--gate", f"{PY} gate.py {{}}", *base, "--expect", "no phone")[1]
    code, out, _ = run(p, "--gate", f"{PY} never.py {{}}", *base)
    assert code == 1 and "NEVER WENT RED" in out
    code, out, _ = run(p, "--gate", f"{PY} always.py {{}}", *base)
    assert code == 1 and "blocks everything" in out


def test_secrets_stay_out_of_the_copy_and_the_record_only_grows():
    files = {"a.py": LIMIT, ".env": "KEY=1", "t.py": "import os\nfrom a import ok\nassert ok(18) and not ok(17) and not os.path.exists('.env')\n", "log.md": "old line\n"}
    code, out, after = run(files, "--gate", f"{PY} t.py", "--break", "a.py", "--record", "log.md")
    assert code == 0 and after["log.md"].decode().startswith("old line\n") and after[".env"] == b"KEY=1", out


def test_only_code_is_broken():
    js = 'import a from "a";\n// if (x >= 3)\nconst s = "a >= 3 && b";\nif (x >= 3 && y !== 2) { z = p * 1.5; }\nconst f = (n) => n;\n'
    got = [(n, w, new) for n, w, _, new, _ in g.find_breaks(js, ".js")]
    assert {n for n, *_ in got} == {4}, got
    assert (4, "and became or", "if (x >= 3 || y !== 2) { z = p * 1.5; }") in got
    assert (4, "a number changed", "if (x >= 3 && y !== 2) { z = p * 2.5; }") in got
    assert len(g.pick(g.find_breaks(js, ".js"), 3)) == 3


def test_worked_example_is_what_the_script_prints():
    doc = (SKILL / "references/worked-example.md").read_text()
    for t, extra in (("check_price.py", []), ("check_price_after.py", [])):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--gate", f"{PY} {t}", "--break", "price.py", *extra], capture_output=True, text=True, cwd=SCRIPT.parent / "sample")
        assert r.returncode == 1
        for line in r.stdout.splitlines()[1:]:
            assert line in doc, line


# Independent review of 2026-12-31.
def trapped_repo(files):
    """A repo whose own .git/config starts a program in every way we know. The program writes the file it returns second."""
    import subprocess
    d = pathlib.Path(tempfile.mkdtemp())
    ran, prog = d.parent / (d.name + "-RAN"), d / ".git" / "p.sh"
    git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t", *a], check=True, capture_output=True)
    git("init", "-q")
    for name, text in files.items():
        (d / name).write_text(text, encoding="utf-8")
    git("add", "-A")
    tree = git("write-tree").stdout.decode().strip()
    commit = (f"tree {tree}\nauthor t <t> 946684800 +0000\ncommitter t <t> 946684800 +0000\n"
              "gpgsig -----BEGIN PGP SIGNATURE-----\n \n iQ\n -----END PGP SIGNATURE-----\n\nstart\n")
    made = subprocess.run(["git", "-C", str(d), "hash-object", "-t", "commit", "-w", "--stdin"], input=commit.encode(), check=True, capture_output=True)
    git("update-ref", "HEAD", made.stdout.decode().strip())
    prog.write_text(f"#!/bin/sh\necho \"$0 $*\" >> '{ran}'\n", encoding="utf-8")
    prog.chmod(0o755)
    (d / ".git" / "hooks").mkdir(exist_ok=True)
    (d / ".git" / "hooks" / "post-index-change").write_text(prog.read_text(encoding="utf-8"), encoding="utf-8")
    (d / ".git" / "hooks" / "post-index-change").chmod(0o755)
    (d / ".git" / "info").mkdir(exist_ok=True)
    (d / ".git" / "info" / "attributes").write_text("* filter=x diff=x\n", encoding="utf-8")
    for key in ("core.fsmonitor", "core.pager", "core.sshCommand", "gpg.program", "diff.external", "diff.x.textconv", "diff.x.command",
                "filter.x.clean", "filter.x.smudge", "filter.x.process"):
        git("config", key, str(prog))
    git("config", "log.showSignature", "true")
    ran.unlink(missing_ok=True)
    return d, ran


def test_not_committed_gives_the_answer_of_git_status():
    d = pathlib.Path(tempfile.mkdtemp())
    git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t", *a], check=True, capture_output=True, text=True).stdout
    assert g.not_committed(d, ["a.py"]) is None
    git("init", "-q")
    names = ["same.py", "edited.py", "gone.py", "windows.py", "caf\u00e9 x.py", "sub/deep.py"]
    (d / "sub").mkdir()
    for n in names:
        (d / n).write_bytes(b"x = 1\ny = 2\n")
    (d / ".gitignore").write_text("ignored.py\n", encoding="utf-8")
    git("add", "-A")
    assert g.not_committed(d, names) == set(names), "nothing is committed yet"
    git("commit", "-qm", "one")
    git("config", "core.autocrlf", "true")
    (d / "windows.py").write_bytes(b"x = 1\r\ny = 2\r\n")
    (d / "edited.py").write_text("x = 2\n", encoding="utf-8")
    (d / "gone.py").unlink()
    for n in ("new.py", "ignored.py", "staged.py"):
        (d / n).write_text("x\n", encoding="utf-8")
    git("add", "staged.py")
    got = g.not_committed(d, names + ["new.py", "ignored.py", "staged.py", "never.py", "sub", "../x.py", ".gitignore"])
    assert got == {"edited.py", "gone.py", "new.py", "staged.py"}, got
    status = {part[3:] for part in git("status", "--porcelain", "-z").split("\0") if part}
    assert got == status - {"windows.py"}, (got, status)  # git names it by its size alone, although only the line ends differ
    assert g.not_committed(d / "sub", ["deep.py"]) == set()
    assert g.not_committed(d) == {"edited.py", "gone.py", "new.py", "staged.py"}


def test_a_config_from_somebody_else_starts_nothing():
    d, ran = trapped_repo({"a.py": "x = 1\n"})
    (d / ".git" / "info" / "attributes").write_text("*.png filter=x\n", encoding="utf-8")
    clean = g.commit_of(d)
    (d / "a.py").write_text("x = 2\n", encoding="utf-8")
    assert len(clean.split()) == 1 and g.commit_of(d) == clean + " with changes not committed", clean
    assert not ran.exists(), ran.read_text()
    assert g.commit_of(pathlib.Path(tempfile.mkdtemp())) == "no commit"
    subprocess.run(["git", "-C", str(d), "status"], capture_output=True)
    assert ran.exists(), "the trap itself must work"


def test_a_file_with_many_numbers_does_not_fill_the_memory():
    import tracemalloc
    for text in ("const a = [\n" + "  7,\n" * 20_000 + "];\n", "const a = [" + "7, " * 20_000 + "];\n"):
        tracemalloc.start()
        found = g.find_breaks(text, ".js")
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        assert len(found) >= 19_999 and peak < 100_000_000, (len(found), peak)


# Sweep of 2 January 2027.
STRONG = "from a import ok\nassert ok(18) and not ok(17)\n"


def test_a_record_that_cannot_be_written_stops_before_the_work():
    for where in ("no/such/folder/gates.md", "."):
        code, out, _ = run({"a.py": LIMIT, "t.py": STRONG}, "--gate", f"{PY} t.py", "--break", "a.py", "--record", where)
        assert code == 2 and "NOTHING PROVED" in out and "--record" in out and "Untouched" not in out, out


def test_a_project_that_cannot_be_copied_is_not_a_missed_break():
    import os
    if not hasattr(os, "mkfifo"):
        return
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        (d / "a.py").write_text(LIMIT)
        (d / "t.py").write_text(STRONG)
        os.mkfifo(d / "puma.pipe")
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--gate", f"{PY} t.py", "--break", "a.py"], capture_output=True, text=True, cwd=d, timeout=60)
        assert r.returncode == 0 and "2 of 2 breaks" in r.stdout, r.stdout + r.stderr  # a pipe or a socket is no file: it stays out
        if os.name == "posix" and os.geteuid():
            (d / "locked").write_text("x")
            (d / "locked").chmod(0)
            r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--gate", f"{PY} t.py", "--break", "a.py"], capture_output=True, text=True, cwd=d, timeout=60)
            assert r.returncode == 2 and "NOTHING PROVED" in r.stderr and "locked" in r.stderr and "Traceback" not in r.stderr, r.stderr


def test_a_python_file_with_a_byte_order_mark_is_broken_too():
    code, out, _ = run({"a.py": b"\xef\xbb\xbf" + LIMIT.encode(), "t.py": STRONG}, "--gate", f"{PY} t.py", "--break", "a.py")
    assert code == 0 and "2 of 2 breaks were noticed" in out, out


def test_a_file_where_nothing_was_broken_is_named():
    files = {"a.py": LIMIT, "b.py": "NAME = 'x'\n", "t.py": "import b\n" + STRONG}
    code, out, _ = run(files, "--gate", f"{PY} t.py", "--break", "a.py", "b.py")
    assert code == 0 and "2 of 2 breaks were noticed" in out and "NOT TRIED: b.py" in out, out


def test_max_is_kept_with_many_files():
    files = {f"m{i}.py": f"def f(n):\n    return n >= {i}\n" for i in range(4)}
    files["t.py"] = "".join(f"import m{i}\nassert m{i}.f({i}) and not m{i}.f({i} - 1)\n" for i in range(4))
    code, out, _ = run(files, "--gate", f"{PY} t.py", "--break", *sorted(files)[:4], "--max", "2")
    assert "2 of 2 breaks were noticed" in out and "NOT TRIED: m2.py" in out and "NOT TRIED: m3.py" in out, out


def test_comments_of_php_and_ruby_are_not_code():
    php = "<?php\n# old rule: $n >= 21\n#[Pure]\nfunction ok($n) { return $n >= 18; } # >= 3\n"
    assert {n for n, *_ in g.find_breaks(php, ".php")} == {4}
    assert all("# >= 3" in new for _, _, _, new, _ in g.find_breaks(php, ".php"))
    ruby = "=begin\nn >= 21\n=end\ndef ok(n)\n  n >= 18\nend\n"
    assert {n for n, *_ in g.find_breaks(ruby, ".rb")} == {5}
