"""Optional maintainer benchmark. Run in a full checkout with tiktoken 0.14.0."""
from pathlib import Path
import subprocess

import tiktoken

ROOT = Path(__file__).resolve().parents[1]
ENCODING = tiktoken.get_encoding("o200k_base")
COMMON = ("safety", "catalog", "decisions", "reporting")
TASKS = {
    "SELF_TEST": (),
    "QUICK": (*COMMON, "workflows"),
    "COMPLIANCE": (*COMMON, "compliance"),
    "RELEASE_REVIEW": (*COMMON, "release-review"),
    "CLIENT_REPORT": ("safety", "portfolio"),
}


def count(path, previous):
    if previous:
        text = subprocess.check_output(["git", "show", "v3.0.0:" + path], cwd=ROOT).decode("utf8")
    else:
        text = (ROOT / path).read_text("utf8")
    return len(ENCODING.encode(text.replace("\r\n", "\n")))


def context(mode, previous):
    files = ["SKILL.md"]
    if mode != "SELF_TEST" and previous:
        files.extend(["docs/platform.md", "references/upgrade.md"])
        if "workflows" not in TASKS[mode]:
            files.append("references/workflows.md")
    files.extend("references/" + key + ".md" for key in TASKS[mode])
    repeat = count(files[0], previous)
    cold = repeat + sum(count(path, previous) for path in files[1:])
    return cold, repeat


def main():
    print("Mode | Cold v3.0.0 | Cold candidate | Repeat v3.0.0 | Repeat candidate")
    for mode in TASKS:
        before, old_repeat = context(mode, True)
        after, repeat = context(mode, False)
        print(mode, before, after, old_repeat, repeat, sep=" | ")
        if after >= before or repeat > 990:
            raise SystemExit("Review context growth in " + mode)


if __name__ == "__main__":
    main()
