import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "manual.py"


class ManualTest(unittest.TestCase):
    def test_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(*args):
                return subprocess.check_output(
                    [sys.executable, str(SCRIPT), *args],
                    env=dict(os.environ, COMSOL_MANUAL_HOME=directory),
                    encoding="utf-8",
                )
            source = Path(directory) / "example.html"
            source.write_text("<p>伝熱 ＡＢＣ getReal</p><script>hidden</script>", encoding="utf-8")
            run("build", str(source))
            self.assertIn("example.html", run("status"))
            self.assertIn("getReal", run("search", "伝熱", "abc"))
            self.assertIn("getReal", run("search", "GETREAL", "--doc", "example"))
            self.assertIn("0 hits", run("search", "hidden"))
            self.assertIn("0 hits", run("search", "伝熱", "absent"))
            self.assertIn("伝熱", run("page", "example", "1"))
