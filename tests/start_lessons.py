#!/usr/bin/env python3
"""Every Start lesson code block must do what the lesson promises.

The twelve Start lessons are read from roy.py itself. Indented code
blocks are taken out of each lesson body. Ordinary lessons are run
as one program, because later blocks may use names from earlier
blocks. Lesson 34 teaches mistakes, so its blocks must fail check
with a plain fix line. Lesson 36 is a website file, so it is
checked and built, never served. Ask lessons get typed answers.
"""
import importlib.util
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
START = [1, 2, 3, 4, 5, 7, 6, 8, 9, 34, 35, 36]
EXPECTED = {
    1: ["hello, world"],
    2: ["hi Ada you are 14"],
    3: ["hello Ada"],
    4: ["you are a teenager"],
    5: ["hip hip hooray", "1", "5"],
    7: ["17", "Ravi 3"],
    6: ["42", "hello, Ada", "10"],
    8: ["ROY", "true", "oy", "hello Ada", "2 + 2 is 4",
        "letters: 3", "ready true"],
    35: ["you got it!"],
}
ANSWERS = {
    3: "Ada\n14\n",
    9: "50\n",
    35: "\n".join(str(n) for n in range(1, 101)) + "\n",
}


def load_lessons():
    spec = importlib.util.spec_from_file_location(
        "roy_toolchain", ROOT / "roy.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.LEARN


def code_blocks(body):
    blocks = []
    current = []
    for line in body.splitlines():
        if line.startswith("    "):
            current.append(line[4:])
        elif line.strip() == "" and current:
            current.append("")
        elif current:
            blocks.append("\n".join(current).rstrip())
            current = []
    if current:
        blocks.append("\n".join(current).rstrip())
    return [block for block in blocks if block.strip()]


def run_roy(args, cwd, answers=""):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py")] + args,
        capture_output=True, text=True, input=answers, cwd=cwd,
        timeout=60)


def main():
    lessons = load_lessons()
    failed = 0
    total_blocks = 0
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        try:
            os.symlink(ROOT / "lib", work / "lib")
        except OSError:
            pass
        for number in START:
            title, body = lessons[number - 1]
            blocks = code_blocks(body)
            total_blocks += len(blocks)
            if not blocks:
                print(f"lesson {number} {title}: no code block found")
                failed += 1
                continue
            if number == 34:
                commands = [b for b in blocks
                            if b.strip().startswith("roy check ")]
                blocks = [b for b in blocks
                          if not b.strip().startswith("roy check ")]
                total_blocks -= len(commands)
                if len(commands) != 1:
                    print("lesson 34 should name the roy check command")
                    failed += 1
                for index, block in enumerate(blocks, 1):
                    path = work / f"lesson34_{index}.roy"
                    path.write_text(block + "\n")
                    got = run_roy(["check", str(path)], work)
                    words = got.stdout + got.stderr
                    if got.returncode == 0 or "fix:" not in words:
                        print(f"lesson 34 block {index} should fail "
                              "check with a fix line")
                        print(words)
                        failed += 1
                print(f"lesson 34 {title}: {len(blocks)} mistake "
                      "blocks fail check with fix lines")
                continue
            program = "\n\n".join(blocks) + "\n"
            path = work / f"lesson{number}.roy"
            path.write_text(program)
            if number == 36:
                got = run_roy(["check", str(path)], work)
                if got.returncode != 0:
                    print("lesson 36 website does not check clean")
                    print(got.stdout)
                    print(got.stderr)
                    failed += 1
                    continue
                built = run_roy(["web", str(path)], work)
                pages = list(work.rglob("index.html"))
                if built.returncode != 0 or not pages:
                    print("lesson 36 website does not build")
                    print(built.stdout)
                    print(built.stderr)
                    failed += 1
                    continue
                print(f"lesson 36 {title}: website checks and builds")
                continue
            got = run_roy(["run", str(path)], work,
                          ANSWERS.get(number, ""))
            if got.returncode != 0:
                print(f"lesson {number} {title}: code failed")
                print(program)
                print(got.stdout)
                print(got.stderr)
                failed += 1
                continue
            missing = [words for words in EXPECTED.get(number, [])
                       if words not in got.stdout]
            if missing:
                print(f"lesson {number} {title}: output missing "
                      f"{missing}")
                print(got.stdout)
                failed += 1
                continue
            print(f"lesson {number} {title}: {len(blocks)} code "
                  "blocks run clean")
    if failed:
        print(f"Start lessons audit failed: {failed} problems")
        return 1
    print(f"Start lessons audit passed: {len(START)} lessons, "
          f"{total_blocks} code blocks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
