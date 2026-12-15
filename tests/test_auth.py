import unittest
from demo.auth import login

class TestAuth(unittest.TestCase):
    def test_login_accepts_valid(self):
        self.assertTrue(login("alice", "tok-1234567890"))
    def test_login_rejects_short(self):
        self.assertFalse(login("bob", "abc"))
    def test_login_rejects_none(self):
        self.assertFalse(login("bob", None))
