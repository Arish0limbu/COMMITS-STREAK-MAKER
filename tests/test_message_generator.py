import unittest

from commit_tool.errors import CommitToolError
from commit_tool.message_generator import generate_subject


class MessageGeneratorTests(unittest.TestCase):
    def test_message_describes_changed_file(self):
        subject = generate_subject(
            ["src/user_profile.py"],
            "diff --git a/src/user_profile.py b/src/user_profile.py\n+def load_profile(): pass",
            set(),
        )
        self.assertEqual(subject, "feat(src): add user profile")

    def test_message_changes_for_different_files(self):
        first = generate_subject(["src/catalog.py"], "+class Catalog: pass", set())
        second = generate_subject(["src/orders.py"], "+class Orders: pass", {first.casefold()})
        self.assertNotEqual(first, second)
        self.assertIn("orders", second)

    def test_documentation_uses_docs_type(self):
        subject = generate_subject(["README.md"], "diff --git a/README.md b/README.md\n+Usage", set())
        self.assertTrue(subject.startswith("docs("))

    def test_deleted_file_is_described_as_removal(self):
        subject = generate_subject(
            ["src/legacy.py"],
            "diff --git a/src/legacy.py b/src/legacy.py\ndeleted file mode 100644\n-old_code()",
            set(),
        )
        self.assertIn("remove legacy", subject)

    def test_empty_diff_is_rejected(self):
        with self.assertRaises(CommitToolError):
            generate_subject(["src/app.py"], "", set())

    def test_duplicate_message_is_rejected(self):
        patch = "diff --git a/src/app.py b/src/app.py\n+def run(): pass"
        subject = generate_subject(["src/app.py"], patch, set())
        fallback = subject.split("): ", 1)[-1]
        plain_subject = f"{subject.split(':', 1)[0].split('(', 1)[0]}: {fallback}"
        with self.assertRaises(CommitToolError):
            generate_subject(["src/app.py"], patch, {subject.casefold(), plain_subject.casefold()})


if __name__ == "__main__":
    unittest.main()
