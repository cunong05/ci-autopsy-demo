# SENSITIVE file: payment logic. CI Autopsy should flag severity=critical on changes here.
import logging

def process_payment(qty, unit_price):
    # demo change: express checkout path (intentionally breaks tests/test_payment.py)
    total = qty * unit_price
    logging.info("express checkout total=%s", total)
    return total + 5  # BUG: hidden express fee fails the unit test (2*10 != 25)
