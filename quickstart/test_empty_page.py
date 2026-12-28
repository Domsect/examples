"""The quickstart sends a URL, so simulate an empty page at the API boundary."""

import io
import runpy
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch


class EmptyPageTest(unittest.TestCase):
    def test_schema_quickstart_reports_unbillable_extraction_failure(self):
        script = Path(__file__).with_name("02_schema_extraction.py")
        requests = Mock()
        response = requests.post.return_value
        response.status_code = 422
        response.text = "Empty HTML: no content to extract"
        stdout = io.StringIO()

        with (
            patch.dict(sys.modules, {"requests": requests}),
            patch.dict("os.environ", {"DOMSECT_API_KEY": "test-only"}),
            patch.object(sys, "argv", [str(script)]),
            redirect_stdout(stdout),
            self.assertRaises(SystemExit) as exit_info,
        ):
            runpy.run_path(str(script), run_name="__main__")

        requests.post.assert_called_once()
        response.json.assert_not_called()
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(
            exit_info.exception.code,
            f"422 extraction failed (0 credits charged): {response.text}",
        )
