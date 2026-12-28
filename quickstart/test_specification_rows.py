import io
import json
import runpy
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch


class SpecificationRowsTest(unittest.TestCase):
    def test_schema_quickstart_preserves_specification_rows_in_json_output(self):
        script = Path(__file__).with_name("02_schema_extraction.py")
        data = {
            "title": "Demo desk",
            "price": "49.00",
            "currency": "USD",
            "in_stock": True,
            "specifications": [
                {"name": "Width", "value": "80", "unit": "cm"},
                {"name": "Width", "value": "31.5", "unit": "in"},
                {"name": "Height", "value": "72", "unit": "cm"},
            ],
        }
        response = Mock(status_code=200)
        response.json.return_value = {
            "data": data,
            "latency_ms": 15,
            "usage": {"credits": 1},
        }
        stdout = io.StringIO()

        with (
            patch.dict("os.environ", {"DOMSECT_API_KEY": "test-only"}),
            patch.object(sys, "argv", [str(script)]),
            patch("requests.sessions.Session.request", return_value=response) as request,
            redirect_stdout(stdout),
        ):
            runpy.run_path(str(script), run_name="__main__")

        request.assert_called_once()
        self.assertEqual(
            request.call_args.kwargs["json"]["schema_definition"]["specifications"],
            "array",
        )
        output = stdout.getvalue().split("data:\n", 1)
        self.assertEqual(len(output), 2, stdout.getvalue())
        self.assertEqual(json.loads(output[1]), data)
