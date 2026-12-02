"""Small, checked Git operations used by the CLI."""
from __future__ import annotations
import subprocess
from pathlib import Path
from .errors import CommitToolError

def run_git(*args: str, cwd: Path | None = None) -> str:
    try:
        result = subprocess.run(["git", *args], cwd=cwd, check=False, capture_output=True,
            text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as exc:
        raise CommitToolError("Git was not found. Install Git for Windows and reopen VS Code.") from exc
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or "unknown Git error"
        raise CommitToolError(detail)
    return result.stdout.strip()

def repository_root() -> Path:
    return Path(run_git("rev-parse", "--show-toplevel"))

def staged_paths(root: Path) -> list[str]:
    output = run_git("diff", "--cached", "--name-only", "--diff-filter=ACMRTD", cwd=root)
    return [line.strip() for line in output.splitlines() if line.strip()]

def staged_summary(root: Path) -> str:
    return run_git("diff", "--cached", "--stat", cwd=root)

def staged_patch(root: Path) -> str:
    return run_git("diff", "--cached", "--no-ext-diff", "--unified=0", cwd=root)

def recent_subjects(root: Path, limit: int = 100) -> set[str]:
    output = run_git("log", f"-{limit}", "--format=%s", cwd=root)
    return {line.strip().casefold() for line in output.splitlines() if line.strip()}

def commit(root: Path, subject: str) -> str:
    return run_git("commit", "-m", subject, cwd=root)
