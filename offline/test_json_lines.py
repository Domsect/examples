"""Run with python -m unittest discover -s offline -p test_json_lines.py"""

import io
import json
import unittest

from json_lines import write_json_lines


class JsonLinesTests(unittest.TestCase):
    def test_each_record_round_trips_on_its_own_line(self):
        records = [
            {"title": 'Café "special"\nlarge', "price": "12.50"},
            {"title": "茶", "tags": ["green", "loose"], "price": None},
        ]
        output = io.StringIO()
        write_json_lines(records, output)

        lines = output.getvalue().splitlines(keepends=True)
        self.assertEqual(len(lines), len(records))
        for line, record in zip(lines, records):
            self.assertTrue(line.endswith("\n"))
            self.assertEqual(json.loads(line), record)

    def test_writes_before_consuming_next_record(self):
        output = io.StringIO()

        def records():
            yield {"title": "first"}
            self.assertEqual(json.loads(output.getvalue()), {"title": "first"})
            yield {"title": "second"}

        write_json_lines(records(), output)
        self.assertEqual(len(output.getvalue().splitlines()), 2)

    def test_empty_input_writes_nothing(self):
        output = io.StringIO()
        write_json_lines([], output)
        self.assertEqual(output.getvalue(), "")
