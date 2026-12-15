import unittest, random

class TestFlaky(unittest.TestCase):
    def test_random_timeout_budget(self):
        # FLAKY by design: passes ~10% of runs (demo untuk flaky detection)
        lucky = random.randint(1, 10)
        self.assertEqual(lucky, 3, "timing budget exceeded (flaky demo)")
