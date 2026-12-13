import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_skill


class ValidateSkillTests(unittest.TestCase):
    def test_current_package_passes(self):
        self.assertEqual(validate_skill.validate(ROOT), [])

    def test_broken_relative_link_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "sample-skill"
            root.mkdir()
            (root / "SKILL.md").write_text("---\nname: sample-skill\ndescription: Example skill.\n---\n\n[missing](missing.md)\n", encoding="utf-8")
            errors = validate_skill.validate(root)
            self.assertTrue(any("broken relative link" in error for error in errors))

    def test_path_escape_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "sample-skill"
            root.mkdir()
            (root / "SKILL.md").write_text("---\nname: sample-skill\ndescription: Example skill.\n---\n\n[outside](../outside.md)\n", encoding="utf-8")
            errors = validate_skill.validate(root)
            self.assertTrue(any("escapes skill directory" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
