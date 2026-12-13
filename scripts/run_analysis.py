"""Run the same analysis and tests locally and on GitHub Actions."""

import os
import shlex
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "analysis-report.md"
CHECKS = (
    (
        "Black",
        (
            "black",
            "--check",
            "--diff",
            "src",
            "tests",
            "scripts",
            "vulture_whitelist.py",
        ),
    ),
    ("Flake8", ("flake8", "src", "--extend-ignore=CCR001")),
    (
        "Flake8 cognitive complexity",
        ("flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"),
    ),
    (
        "Pyrefly",
        (
            "pyrefly",
            "check",
            "--config",
            "pyrefly.toml",
            "--use-ignore-files=false",
            "--python-interpreter-path",
            sys.executable,
        ),
    ),
    ("Vulture", ("vulture", "src", "vulture_whitelist.py")),
    ("Bandit", ("bandit", "-r", "src")),
    ("pytest", ("pytest", "-q")),
)


def run_check(arguments):
    command = [sys.executable, "-m", *arguments]
    result = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"},
        check=False,
    )
    return result.returncode, result.stdout


def markdown_section(name, arguments, code, output):
    # A longer fence also accommodates any backticks printed by a tool.
    fence = "````"
    while fence in output:
        fence += "`"
    command = shlex.join(("python", "-m", *arguments))
    return (
        f"## {name}\n\n"
        f"Command `{command}`\n\n"
        f"Exit code **{code}**\n\n"
        f"{fence}text\n{output.rstrip() or '(no console output)'}\n{fence}\n"
    )


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    sections = []
    statuses = []
    for name, arguments in CHECKS:
        print(f"Running {name}", flush=True)
        code, output = run_check(arguments)
        if output:
            print(output.rstrip())
        print(f"{name} exited with code {code}", flush=True)
        statuses.append((name, code))
        sections.append(markdown_section(name, arguments, code, output))

    lines = ["| Check | Exit code |", "| --- | ---: |"]
    lines.extend(f"| {name} | {code} |" for name, code in statuses)
    heading = "# Static analysis and test report"
    summary = "\n".join(lines)
    report = "\n\n".join([heading, summary, *sections])
    REPORT.write_text(report, encoding="utf-8")

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with Path(summary_path).open("a", encoding="utf-8") as file:
            file.write(
                f"{heading}\n\n{summary}\n\nSee the artifact for console output.\n"
            )

    return int(any(code != 0 for _, code in statuses))


if __name__ == "__main__":
    sys.exit(main())
