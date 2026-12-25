import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import mock_open, patch


class BatchInputTests(unittest.TestCase):
    @patch("requests.post")
    def test_only_nonblank_trimmed_urls_are_submitted(self, post):
        script = Path(__file__).with_name("03_batch_extract.py")
        with patch.dict(os.environ, DOMSECT_API_KEY="test"):
            batch = runpy.run_path(str(script))

        url = "https://example.com/product"
        batch["URLS"][:] = ["", " \t", f" {url}\r\n"]
        post.return_value.status_code = 404
        with patch("builtins.open", mock_open()), patch("builtins.print"):
            batch["main"]()

        post.assert_called_once()
        self.assertEqual(post.call_args.kwargs["json"]["url"], url)
