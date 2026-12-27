"""Backend compare: same programs, same output, every backend.

Run: python3 tests/backend_compare.py
Runs a small set of programs on the C backend and the JavaScript
backend, and on LLVM when its tools are present, then compares the
output word for word. Also checks every examples/*.roy file with
roy check. Examples that need typing or serve a website are named
with the reason and skipped for running, never silently.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROY = os.path.join(ROOT, "roy.py")

PROGRAMS = {
    "hello": 'say "hello", "world"\n',
    "fib": ("def fib(n: int) -> int:\n"
            "    if n < 2:\n"
            "        give back n\n"
            "    give back fib(n - 1) + fib(n - 2)\n"
            "say fib(15)\n"),
    "lists": ("set friends to [\"Asha\", \"Ravi\", \"Meera\"]\n"
              "for name in friends:\n"
              "    say name\n"
              "say len(friends)\n"),
    "promise": ("def greet(name: str) -> str:\n"
                "    promise name is not empty\n"
                "    give back \"hello \" + name\n"
                "say greet(\"Asha\")\n"),
    "records": ("set person to {\"name\": \"Asha\", \"age\": 12}\n"
                "say person[\"name\"], person[\"age\"]\n"),
}

# Examples checked but not run here, with the reason in plain words.
RUN_SKIP = {
    "guess.roy": "asks the visitor to type guesses",
    "roysite.roy": "a website file, built with roy web",
    "webapp.roy": "serves a web app and keeps running",
    "chat.roy": "waits for typed chat lines",
}


def run(cmd, cwd=None, env=None):
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd,
                          stdin=subprocess.DEVNULL, timeout=120, env=env)
    return proc.returncode, proc.stdout, proc.stderr


def main():
    failed = 0
    # LLVM tools must agree on version, a clang 23 runtime bitcode
    # cannot be read by llvm-link 18. Prefer one matching folder.
    llvm_env = None
    for cand in sorted(os.listdir("/usr/lib"), key=lambda c: (c != "llvm-18", c)) \
            if os.path.isdir("/usr/lib") else []:
        bindir = os.path.join("/usr/lib", cand, "bin")
        if cand.startswith("llvm-") and \
                os.path.exists(os.path.join(bindir, "clang")) and \
                os.path.exists(os.path.join(bindir, "llvm-config")):
            llvm_env = dict(os.environ)
            llvm_env["PATH"] = bindir + os.pathsep + llvm_env["PATH"]
            print(f"LLVM tools from {bindir}")
            break
    if llvm_env is None and shutil.which("clang") and \
            shutil.which("llvm-config"):
        llvm_env = dict(os.environ)
    llvm_ready = llvm_env is not None
    if not llvm_ready:
        print("skip LLVM: clang or llvm-config not found on this machine")
    node_ready = bool(shutil.which("node"))
    if not node_ready:
        print("skip JavaScript: node not found on this machine")
    with tempfile.TemporaryDirectory() as tmp:
        for name, code in PROGRAMS.items():
            path = os.path.join(tmp, name + ".roy")
            open(path, "w", encoding="utf-8").write(code)
            code_c, out_c, err_c = run([sys.executable, ROY, "run", path])
            if code_c != 0:
                print(f"FAIL {name} C backend:\n{out_c}{err_c}")
                failed += 1
                continue
            print(f"ok   {name} C: {out_c.strip()!r}")
            if node_ready:
                code_j, out_j, err_j = run([sys.executable, ROY, "js", path],
                                           cwd=tmp)
                js_path = os.path.join(tmp, name + ".js")
                if code_j == 0 and os.path.exists(js_path):
                    code_j, out_j, err_j = run(["node", js_path])
                if code_j != 0 or out_j != out_c:
                    print(f"FAIL {name} JavaScript: wanted {out_c!r} "
                          f"got {out_j!r}\n{err_j}")
                    failed += 1
                else:
                    print(f"ok   {name} JavaScript matches C")
            if llvm_ready:
                code_l, out_l, err_l = run(
                    [sys.executable, ROY, "run", path, "--llvm"],
                    env=llvm_env)
                if code_l != 0 or out_l != out_c:
                    print(f"FAIL {name} LLVM: wanted {out_c!r} "
                          f"got {out_l!r}\n{err_l}")
                    failed += 1
                else:
                    print(f"ok   {name} LLVM matches C")
    examples = sorted(f for f in os.listdir(os.path.join(ROOT, "examples"))
                      if f.endswith(".roy"))
    checked = 0
    for name in examples:
        path = os.path.join(ROOT, "examples", name)
        code, out, err = run([sys.executable, ROY, "check", path])
        if code != 0:
            print(f"FAIL example {name}:\n{out}{err}")
            failed += 1
        else:
            checked += 1
        if name in RUN_SKIP:
            print(f"note example {name} checked, not run: "
                  f"{RUN_SKIP[name]}")
    print(f"{checked} of {len(examples)} examples pass roy check")
    if failed:
        print(f"{failed} backend compare failure(s)")
        return 1
    print("all backend outputs match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
