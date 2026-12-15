import unittest
try:
    from checkout import process_payment
except ImportError:
    from demo.checkout import process_payment

class TestPayment(unittest.TestCase):
    def test_total(self):
        # INTENTIONAL failure: 2 * 10 != 25 (engineered CI failure for demo)
        self.assertEqual(process_payment(2, 10), 20)
