import io, unittest, zipfile
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "code-intelligence"))
from analyzer import analyze_file, analyze_zip


class AnalyzerTest(unittest.TestCase):
    def test_python_functions(self):
        r = analyze_file("a.py", "def add(a, b):\n    return a + b\n")
        self.assertEqual((r["functions"], r["syntax"]), (["add"], "ok"))

    def test_python_syntax_error(self):
        self.assertTrue(analyze_file("a.py", "def (:")["syntax"].startswith("error"))

    def test_javascript(self):
        r = analyze_file("a.js", "function a(){}\nconst b = () => 1")
        self.assertEqual(r["functions"], ["a", "b"])

    def test_zip(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("x.py", "def f(): pass")
            z.writestr("notes.bin", "x")
        r = analyze_zip(buf.getvalue())
        self.assertEqual((len(r["files"]), r["skipped"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
