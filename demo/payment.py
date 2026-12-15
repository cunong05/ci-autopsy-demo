# SENSITIVE file: payment logic.
import logging

def process_payment(qty, unit_price):
    total = qty * unit_price
    logging.info("checkout total=%s", total)
    return total  # fixed: removed hidden express fee from PR #1 (main must be green)
