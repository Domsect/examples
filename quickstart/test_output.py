import io
import json
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, mock_open, patch


TITLE = "Café 東京 🚀"
DATA = {"title": TITLE}


class QuickstartOutputTests(unittest.TestCase):
    def capture(self, script, encoding):
        output = io.TextIOWrapper(io.BytesIO(), encoding=encoding)
        requests = Mock()
        requests.post.return_value.status_code = 200
        requests.post.return_value.json.return_value = {
            "data": DATA, "usage": {"credits": 1}, "latency_ms": 5,
        }
        with patch.dict("sys.modules", requests=requests), redirect_stdout(output), \
                patch.dict("os.environ", DOMSECT_API_KEY="offline"), patch("sys.argv", [script]):
            runpy.run_path(str(Path(__file__).with_name(script)), run_name="__main__")
        output.seek(0)
        return output.read()

    def test_hello_world(self):
        script = "01_hello_world.py"
        self.assertIn(ascii(DATA), self.capture(script, "ascii"))
        self.assertIn(TITLE, self.capture(script, "utf-8"))

    def test_schema_output_remains_json(self):
        for encoding in ("ascii", "cp1252", "utf-8"):
            with self.subTest(encoding=encoding):
                output = self.capture("02_schema_extraction.py", encoding)
                self.assertEqual(json.loads(output.split("data:\n")[1]), DATA)
                if encoding == "utf-8":
                    self.assertIn(TITLE, output)

    def test_batch_save_on_ascii_terminal(self):
        with patch("builtins.open", mock_open()) as saved:
            output = self.capture("03_batch_extract.py", "ascii")
        self.assertIn("batch_results.json", output)
        saved.assert_called_with("batch_results.json", "w", encoding="utf-8")
        self.assertIn(TITLE, "".join(call.args[0] for call in saved().write.call_args_list))

    def test_batch_unicode_status(self):
        with patch.dict("sys.modules", requests=Mock()), patch.dict("os.environ", DOMSECT_API_KEY="offline"):
            batch = runpy.run_path(str(Path(__file__).with_name("03_batch_extract.py")))
        output = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
        with redirect_stdout(output):
            batch["print_result"](f"[FAIL] {TITLE}")
        output.seek(0)
        self.assertEqual(output.read(), f"[FAIL] {ascii(TITLE)[1:-1]}\n")
