#!/usr/bin/env python3
"""The replace preview tool written in Roy must never edit.

It builds a small folder with nested Roy files, a file that is
not Roy, and a hidden folder, then checks the dry run counts,
the before and after preview, ignore case matching, plain
refusals, and that every file is byte for byte unchanged.
"""
import hashlib
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "replace.roy"), "--", *args],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    failed = 0

    def want(condition, label, run=None):
        nonlocal failed
        if not condition:
            print("replace preview failed:", label)
            if run is not None:
                print(run.stdout)
                print(run.stderr)
                print("exit", run.returncode)
            failed += 1

    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        main_file = base / "main.roy"
        main_file.write_text(
            "set score to 10\n"
            "say score + score\n"
            "say \"Score\"\n")
        nested = base / "games"
        nested.mkdir()
        quiz = nested / "quiz.roy"
        quiz.write_text("# keep the score here\nsay \"done\"\n")
        note = base / "notes.md"
        note.write_text("score in a note\n")
        hidden = base / ".hidden"
        hidden.mkdir()
        secret = hidden / "secret.roy"
        secret.write_text("set score to 99\n")
        before = {path: digest(path)
                  for path in (main_file, quiz, note, secret)}

        run = run_tool("score", "points", str(base), "--preview")
        out = run.stdout
        wanted = [
            "Preview only: no files will be changed.",
            "main.roy:1 (1 match)",
            "before: set score to 10",
            "after:  set points to 10",
            "main.roy:2 (2 matches)",
            "after:  say points + points",
            "quiz.roy:1 (1 match)",
            "Would change 4 matches on 3 lines in 2 files.",
            "Files read: 2",
            "No files were changed.",
        ]
        want(run.returncode == 0, "preview exit code", run)
        for line in wanted:
            want(line in out, "missing or wrong line: " + line, run)
        want("notes.md" not in out, "non Roy file was reported", run)
        want("secret.roy" not in out, "hidden file was reported", run)
        want("Score" not in out, "exact match ignored letter case", run)

        loose = run_tool("Score", "points", str(base), "--ignore-case")
        want(loose.returncode == 0, "ignore case exit code", loose)
        want("Would change 5 matches on 4 lines in 2 files."
             in loose.stdout, "ignore case count", loose)
        want("after:  say \"points\"" in loose.stdout,
             "ignore case preview", loose)

        same = run_tool("score", "score", str(main_file))
        want("Found 3 matches on 2 lines in 1 file." in same.stdout,
             "same word count", same)
        want("no change is needed" in same.stdout,
             "same word message", same)

        none = run_tool("zebra", "horse", str(base))
        want("No matches found." in none.stdout,
             "no match message", none)
        want("No files were changed." in none.stdout,
             "no match safety message", none)

        write = run_tool("score", "points", str(base), "--write")
        want(write.returncode == 2, "write flag exit code", write)
        want("preview only" in write.stdout,
             "write flag refusal", write)

        missing_words = run_tool("score")
        want(missing_words.returncode == 2,
             "missing words exit code", missing_words)
        want("which word" in missing_words.stdout,
             "missing words message", missing_words)

        bad = run_tool("score", "points", str(base / "missing"))
        want(bad.returncode == 5, "missing folder exit code", bad)
        want("no file or folder found" in bad.stdout,
             "missing folder message", bad)

        not_roy = run_tool("score", "points", str(note))
        want(not_roy.returncode == 2, "non Roy exit code", not_roy)
        want("is not a Roy file" in not_roy.stdout,
             "non Roy message", not_roy)

        for path, old_digest in before.items():
            want(digest(path) == old_digest,
                 "file changed: " + str(path))

    if failed:
        return 1
    print("replace preview tool in Roy counts truly and edits nothing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
