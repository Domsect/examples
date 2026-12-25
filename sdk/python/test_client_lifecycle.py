import unittest
from unittest.mock import patch

from domsect import DomSectClient, DomSectError


@patch("domsect.requests.Session")
class ClientLifecycleTests(unittest.TestCase):
    def test_reuses_session_until_context_exit(self, session_factory):
        session = session_factory.return_value
        response = session.post.return_value
        response.status_code = 200
        response.json.return_value = {"data": {"title": "Example"}}

        client = DomSectClient(api_key="offline")
        with client as active:
            self.assertIs(active, client)
            active.extract("https://example.com/a")
            active.extract("https://example.com/b")
            session_factory.assert_called_once_with()
            self.assertEqual(session.post.call_count, 2)
            session.close.assert_not_called()
        session.close.assert_called_once_with()

    def test_closes_without_suppressing_caller_exception(self, session_factory):
        with self.assertRaisesRegex(ValueError, "caller failure"):
            with DomSectClient(api_key="offline"):
                raise ValueError("caller failure")
        session_factory.return_value.close.assert_called_once_with()

    def test_close_is_idempotent_and_prevents_reuse(self, session_factory):
        client = DomSectClient(api_key="offline")
        client.close()
        client.close()
        with self.assertRaisesRegex(DomSectError, "closed"):
            client.extract("https://example.com")
        with self.assertRaisesRegex(DomSectError, "closed"):
            with client:
                self.fail("closed client entered")
        session_factory.return_value.close.assert_called_once_with()
        session_factory.return_value.post.assert_not_called()
