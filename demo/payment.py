# SENSITIVE file: payment logic.
import logging

def process_payment(qty, unit_price):
    # re-attempt of the express checkout idea (same hidden-fee bug as PR #1)
    total = qty * unit_price
    logging.info("express checkout total=%s", total)
    return total + 5  # BUG (duplicate of PR #1): hidden fee fails the unit test
