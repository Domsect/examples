import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

import requests


class BatchResponseTests(unittest.TestCase):
    @patch("requests.post")
    def test_invalid_json_fails_only_the_affected_url(self, post):
        script = Path(__file__).with_name("03_batch_extract.py")
        with patch.dict(os.environ, DOMSECT_API_KEY="test"):
            extract_one = runpy.run_path(str(script))["extract_one"]

        response = requests.Response()
        response.status_code = 200
        response._content = b"<html>Gateway error</html>"
        post.return_value = response
        url = "https://example.com/product"

        self.assertEqual(extract_one(url), (url, False, "HTTP 200: invalid JSON"))
        post.assert_called_once()
