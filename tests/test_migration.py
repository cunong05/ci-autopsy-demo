import unittest
from demo.migration import migration_enabled, run_migration

class TestMigration(unittest.TestCase):
    def test_flag_off_by_default(self):
        self.assertFalse(migration_enabled("express_migration"))
    def test_run_skipped(self):
        self.assertIn("skipped", run_migration([]))
