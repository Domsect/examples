import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from asyncio_example import extract_title


class AsyncioExampleTest(unittest.IsolatedAsyncioTestCase):
    async def test_extracts_once_off_the_event_loop(self):
        loop_thread = threading.current_thread()

        def extract(url, *, schema):
            self.assertIsNot(threading.current_thread(), loop_thread)
            return SimpleNamespace(data={"title": "Offline fixture"})

        client = Mock()
        client.extract.side_effect = extract
        self.assertEqual(await extract_title(client), "Offline fixture")
        client.extract.assert_called_once_with(
            "https://example.com", schema={"title": "string"}
        )
