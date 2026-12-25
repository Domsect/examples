import unittest
from unittest.mock import Mock, patch

from domsect import (
    AuthenticationError,
    BadRequestError,
    DomSectClient,
    DomSectError,
    ExtractionFailedError,
    PageUnfetchableError,
    ServerError,
)


class HttpErrorTests(unittest.TestCase):
    @patch("requests.Session.post")
    def test_http_failures_raise_once_and_preserve_credits(self, post):
        client = DomSectClient(api_key="test")
        url = "https://example.com/product"
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"data": {}, "usage": {"credits": 2}}
        client.extract(url, engine="athena")
        self.assertEqual(client.credits_used, 2)

        for status, expected in (
            (400, BadRequestError),
            (401, AuthenticationError),
            (404, PageUnfetchableError),
            (422, ExtractionFailedError),
            (403, DomSectError),
            (500, ServerError),
            (503, ServerError),
        ):
            with self.subTest(status=status):
                post.reset_mock()
                post.return_value = Mock(status_code=status, text="request failed")

                with self.assertRaises(DomSectError) as caught:
                    client.extract(url)

                self.assertIs(type(caught.exception), expected)
                self.assertIn(f"HTTP {status}", str(caught.exception))
                self.assertIn("request failed", str(caught.exception))
                post.assert_called_once()
                self.assertEqual(client.credits_used, 2)
