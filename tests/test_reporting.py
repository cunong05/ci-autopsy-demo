import unittest
from demo.reporting import daily_report

class TestReporting(unittest.TestCase):
    def test_report(self):
        r = daily_report([(2, 10), (1, 5)])
        self.assertEqual(r["orders"], 2)
        self.assertEqual(r["revenue"], 25)
