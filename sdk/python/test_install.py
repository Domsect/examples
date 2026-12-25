"""Exercise both README install options offline with requests already installed."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SDK = Path(__file__).resolve().parent
PROBE = """
import sys

def block_network(event, args):
    if event.startswith("socket."):
        raise AssertionError(event)

sys.addaudithook(block_network)

import domsect
from domsect import DomSectClient, ExtractionFailedError
print(domsect.__file__)
"""


class InstallTests(unittest.TestCase):
    def check_import(self, project, pythonpath):
        result = subprocess.run(
            [sys.executable, "-B", "-c", PROBE],
            cwd=project,
            env={**os.environ, "PYTHONPATH": pythonpath, "DOMSECT_API_KEY": ""},
            check=True, stdout=subprocess.PIPE, text=True, timeout=10,
        )
        expected = Path(pythonpath or project) / "domsect" / "__init__.py"
        self.assertEqual(Path(result.stdout.strip()).resolve(), expected.resolve())

    def test_absolute_pythonpath(self):
        with tempfile.TemporaryDirectory() as project:
            self.check_import(project, str(SDK))

    def test_copied_package(self):
        with tempfile.TemporaryDirectory() as project:
            shutil.copytree(SDK / "domsect", Path(project) / "domsect")
            self.check_import(project, "")


if __name__ == "__main__":
    unittest.main()
