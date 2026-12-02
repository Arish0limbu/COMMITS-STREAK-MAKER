"""Generate a concise commit subject from staged paths and diff content."""
from __future__ import annotations
from pathlib import PurePosixPath
from .config import COMMIT_SUBJECT_PREFIXES, MAX_SUBJECT_LENGTH
from .errors import CommitToolError

def _scope(paths: list[str]) -> str:
    parents = {PurePosixPath(path.replace("\\", "/")).parent.name for path in paths}
    parents.discard("")
    parents.discard(".")
    if len(parents) == 1:
        return next(iter(parents))
    suffixes = {PurePosixPath(path).suffix.lower() for path in paths}
    suffixes.discard("")
    if len(suffixes) == 1:
        names = {".py": "python", ".js": "javascript", ".ts": "typescript", ".html": "web", ".css": "web", ".md": "docs"}
        return names.get(next(iter(suffixes)), next(iter(suffixes)).lstrip("."))
    return "project"

def _kind(paths: list[str], patch: str) -> tuple[str, str]:
    lower_paths = [path.lower() for path in paths]
    if all(path.endswith((".md", ".rst", ".txt")) for path in lower_paths):
        return "docs", "update project documentation"
    if all(path.endswith(("_test.py", ".spec.js", ".test.js")) or "test" in path for path in lower_paths):
        return "test", "update automated tests"
    if any(line.startswith("deleted file mode ") for line in patch.splitlines()):
        return "refactor", "remove"
    if any(line.startswith("+") and not line.startswith("+++") for line in patch.splitlines()):
        if any(line.startswith("-") and not line.startswith("---") for line in patch.splitlines()):
            return "refactor", "refine"
        return "feat", "add"
    return "chore", "update"


def _description(paths: list[str], action: str) -> str:
    stems = []
    for path in paths[:2]:
        stem = PurePosixPath(path.replace("\\", "/")).stem
        clean = " ".join(part for part in stem.replace("_", " ").replace("-", " ").split() if part)
        if clean and clean.casefold() not in {value.casefold() for value in stems}:
            stems.append(clean)
    if not stems:
        return f"{action} project files"
    suffix = f" and {len(paths) - len(stems)} more files" if len(paths) > len(stems) else ""
    return f"{action} {' and '.join(stems)}{suffix}"

def generate_subject(paths: list[str], patch: str, previous: set[str]) -> str:
    if not paths or not patch.strip():
        raise CommitToolError("There are no staged content changes to commit.")
    kind, action = _kind(paths, patch)
    scope = _scope(paths)
    description = _description(paths, action)
    candidates = [f"{kind}({scope}): {description}", f"{kind}: {description}"]
    for candidate in candidates:
        if len(candidate) <= MAX_SUBJECT_LENGTH and candidate.casefold() not in previous:
            return candidate
    raise CommitToolError("A unique descriptive subject could not be generated. Review the staged changes and commit them with your own message.")

def validate_prefix(subject: str) -> None:
    prefix = subject.split(":", 1)[0].split("(", 1)[0]
    if prefix not in COMMIT_SUBJECT_PREFIXES:
        raise CommitToolError("Generated commit subject has an unsupported type.")
