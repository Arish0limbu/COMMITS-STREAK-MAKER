"""Command line interface."""
from __future__ import annotations
import argparse
import sys
from .errors import CommitToolError
from .git_ops import commit, recent_subjects, repository_root, staged_patch, staged_paths, staged_summary
from .message_generator import generate_subject, validate_prefix

def main() -> int:
    parser = argparse.ArgumentParser(description="Create one descriptive commit from changes you have staged in Git.")
    parser.add_argument("--dry-run", action="store_true", help="show the proposed subject without committing")
    args = parser.parse_args()
    try:
        root = repository_root()
        print(f"[1/3] Repository: {root}")
        paths = staged_paths(root)
        if not paths:
            raise CommitToolError("Nothing is staged. Make a real project change, inspect it, then stage it in VS Code or with git add.")
        patch = staged_patch(root)
        subject = generate_subject(paths, patch, recent_subjects(root))
        validate_prefix(subject)
        print("[2/3] Staged changes:")
        print(staged_summary(root))
        print(f"      Proposed: {subject}")
        if args.dry_run:
            print("[3/3] Dry run complete; no commit was created.")
            return 0
        print("[3/3] Creating commit...")
        commit(root, subject)
        print(f"Success: {subject}")
        print("Push is a separate step: use the VS Code Source Control view or git push.")
        return 0
    except CommitToolError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
