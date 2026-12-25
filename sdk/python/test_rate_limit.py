"""Offline tests for the Python SDK's HTTP 429 retry delays."""

import unittest
from unittest.mock import Mock, call, patch

from domsect import DomSectClient, RateLimitError


def rate_limited(retry_after=None):
    headers = {} if retry_after is None else {"Retry-After": retry_after}
    return Mock(status_code=429, headers=headers)


@patch("domsect.time.sleep")
@patch("domsect.requests.Session.post")
class RateLimitTests(unittest.TestCase):
    def test_retry_after_overrides_only_the_current_delay(self, post, sleep):
        client = DomSectClient(api_key="offline")
        success = Mock(status_code=200)
        success.json.return_value = {"data": {"title": "Recovered"}}
        post.side_effect = [rate_limited(), rate_limited("7"), rate_limited(), success]

        result = client.extract("https://example.com")

        self.assertEqual(result.data, {"title": "Recovered"})
        self.assertEqual(sleep.call_args_list, [call(1), call(7), call(4)])
        self.assertEqual(post.call_count, 4)

    def test_exponential_backoff_stops_before_final_429(self, post, sleep):
        client = DomSectClient(api_key="offline", max_429_retries=3)
        post.return_value = rate_limited()

        with self.assertRaises(RateLimitError):
            client.extract("https://example.com")

        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4)])
        self.assertEqual(post.call_count, 4)

    def test_zero_retries_skips_even_a_server_supplied_delay(self, post, sleep):
        client = DomSectClient(api_key="offline", max_429_retries=0)
        post.return_value = rate_limited("10")

        with self.assertRaises(RateLimitError):
            client.extract("https://example.com")

        sleep.assert_not_called()
        post.assert_called_once()
