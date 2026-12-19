import stat
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from zipgate import check


class ZipgateTests(unittest.TestCase):
    def make(self, entries):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "demo.zip"
            with ZipFile(path, "w") as file:
                for name, content in entries:
                    file.writestr(name, content)
            return check(path)

    def test_valid(self):
        self.assertEqual(self.make([("index.html", "x"), ("assets/style.css", "y")]), (2, 2, []))

    def test_requires_root_index(self):
        self.assertIn("missing non-empty index.html at archive root",
                      self.make([("bundle/index.html", "x")])[2])

    def test_rejects_private_files_and_path_conflicts(self):
        result = self.make([("index.html", "x"), (".env", "x"), ("../leak", "x"),
                            ("trace.har", "x"), ("Assets/A", "x"), ("assets/a", "x")])[2]
        self.assertEqual(len(result), 4)
        self.assertIn("repeated path", result[-1])

    def test_rejects_file_used_as_directory(self):
        for pair in ([("Assets", "x"), ("assets/style.css", "y")],
                     [("assets/style.css", "y"), ("Assets", "x")]):
            with self.subTest(entries=pair):
                self.assertIn("a path is used as both a file and a directory",
                              self.make([("index.html", "x"), *pair])[2])

    def test_rejects_symlink(self):
        link = ZipInfo("assets/link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        self.assertEqual(self.make([("index.html", "x"), (link, "target")])[2],
                         ['"assets/link": symlink'])
