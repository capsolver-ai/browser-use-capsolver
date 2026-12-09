from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = sorted((ROOT / "examples").rglob("*.py"))


class DemoRepositoryTests(unittest.TestCase):
    def test_contains_python_examples(self) -> None:
        self.assertTrue(EXAMPLES, "At least one runnable Python example is required")

    def test_examples_compile(self) -> None:
        for path in EXAMPLES:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")

    def test_stdio_configuration_and_assets(self) -> None:
        helper = (ROOT / "examples" / "label_flow.py").read_text()
        self.assertIn("stdio_client", helper)
        self.assertIn('"CAPSOLVER_OFFLINE": "0"', helper)
        for stem in ("Folder", "Paper", "Pencil"):
            image = ROOT / "examples" / "samples" / (stem + ".png")
            self.assertTrue(image.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_repository_is_not_a_distribution_package(self) -> None:
        self.assertFalse((ROOT / "pyproject.toml").exists())
        self.assertFalse((ROOT / "setup.py").exists())
        self.assertFalse((ROOT / ".github" / "workflows" / "publish.yml").exists())


if __name__ == "__main__":
    unittest.main()
