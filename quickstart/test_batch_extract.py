import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch


@patch("requests.post")
@patch("time.sleep")
class BatchRetryTests(unittest.TestCase):
    def setUp(self):
        script = Path(__file__).with_name("03_batch_extract.py")
        with patch.dict(os.environ, DOMSECT_API_KEY="test"):
            self.extract_one = runpy.run_path(str(script))["extract_one"]
        self.url = "https://example.com/product"

    def test_honors_retry_after_then_returns_success(self, sleep, post):
        body = {"data": {"title": "Example"}}
        success = Mock(status_code=200)
        success.json.return_value = body
        post.side_effect = [
            Mock(status_code=429, headers={"Retry-After": "7"}),
            success,
        ]

        self.assertEqual(self.extract_one(self.url), (self.url, True, body))
        sleep.assert_called_once_with(7)

    def test_backoff_only_between_attempts(self, sleep, post):
        post.return_value = Mock(status_code=429, headers={})

        result = self.extract_one(self.url)

        self.assertEqual(result, (self.url, False, "rate limited after retries"))
        self.assertEqual(post.call_count, 5)
        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4), call(8)])
