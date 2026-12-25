import io
import os
import runpy
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch


class QuickstartImportTests(unittest.TestCase):
    def test_import_does_not_run_cli(self):
        for script in Path(__file__).parent.glob("[0-9]*.py"):
            for env in ({}, {"DOMSECT_API_KEY": "offline"}):
                with self.subTest(script=script.name, configured=bool(env)):
                    requests = Mock()
                    requests.post.side_effect = AssertionError("HTTP request on import")
                    output = io.StringIO()
                    with (
                        patch.dict(os.environ, env, clear=True),
                        patch.dict("sys.modules", requests=requests),
                        patch("sys.argv", ["host", "--unrelated"]),
                        redirect_stdout(output),
                        redirect_stderr(output),
                    ):
                        runpy.run_path(str(script))
                    requests.post.assert_not_called()
                    self.assertEqual(output.getvalue(), "")
