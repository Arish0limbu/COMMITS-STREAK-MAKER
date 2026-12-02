# Commit Helper

A Windows 11 friendly Python command line tool for making one clear Git commit from real changes you have reviewed and staged. It derives a Conventional Commit style subject from staged file types and the diff, checks recent subjects for duplicates, and reports Git errors in the terminal.

It does not invent code changes, generate empty commits, rewrite history, or push to GitHub. Each commit stays tied to actual work in the repository. Review and stage changes in VS Code, run the helper, then push when ready.

## Requirements

- Windows 11
- Git for Windows, available on PATH
- Python 3.10 or newer
- A Git repository with at least one commit and a configured author identity

There are no third-party Python dependencies.

## Run from VS Code

1. Open the target repository folder in VS Code.
2. Make a real code, documentation, or test change.
3. Inspect the change in Source Control and stage the files you want included.
4. Open the integrated terminal and run: python main.py --dry-run
5. If the proposed subject and staged diff look right, run: python main.py
6. Push separately when ready: git push

The same commands work with python instead of py if that is how Python is installed.

## What it does

- Detects the repository root and reads only staged changes.
- Refuses to proceed if there are no staged content changes.
- Builds a short subject from changed paths and the staged diff.
- Checks up to the 100 most recent commit subjects to avoid reusing one.
- Creates exactly one commit for the staged change set.
- Prints progress and actionable Git errors.
- Includes automated tests using Python's built-in unittest runner.

## Run the tests

From the project root, run: python -m unittest discover -s tests -v

The tool never stages files on your behalf. This lets you keep secrets, build outputs, or unrelated edits out of a commit. A duplicate subject causes a clear error instead of silently adding meaningless variations.

## Project layout

    .
    ├── main.py
    ├── commit_tool/
    │   ├── cli.py
    │   ├── config.py
    │   ├── errors.py
    │   ├── git_ops.py
    │   └── message_generator.py
    ├── tests/
    │   ├── test_cli.py
    │   └── test_message_generator.py
    ├── requirements.txt
    └── README.md

## Troubleshooting

- Git was not found: install Git for Windows, make sure git works in a new terminal, and restart VS Code.
- Nothing is staged: use Source Control to inspect and stage a genuine change, or run git add <path>.
- Commit identity is missing: configure git config --global user.name and git config --global user.email.
- Authentication or push fails: this helper does not push. Use VS Code GitHub sign-in or configure Git Credential Manager, then run git push and follow Git's guidance.
- Generated message was already used: review the change and provide a distinct message with git commit -m "type(scope): describe the actual change".

## Safety

The program creates one commit from existing staged work and leaves pushing, authentication, and branch decisions to Git and the user. It does not amend commits, force-push, or change the configured branch.
