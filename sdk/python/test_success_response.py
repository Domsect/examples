import unittest
from unittest.mock import patch

from domsect import DomSectClient, DomSectError


class SuccessResponseTests(unittest.TestCase):
    @patch("requests.Session.post")
    def test_rejects_http_200_without_data_object(self, post):
        client = DomSectClient(api_key="test")
        url = "https://example.com/product"
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"data": {}, "usage": {"credits": 2}}
        self.assertEqual(client.extract(url, engine="athena").data, {})
        self.assertEqual(client.credits_used, 2)

        for body in (
            None,
            [],
            {"usage": {"credits": 3}},
            {"data": None, "usage": {"credits": 3}},
            {"data": [], "usage": {"credits": 3}},
        ):
            with self.subTest(body=body):
                post.reset_mock()
                post.return_value.json.return_value = body

                with self.assertRaisesRegex(DomSectError, r"HTTP 200.*data object"):
                    client.extract(url)

                post.assert_called_once()
                self.assertEqual(client.credits_used, 2)
