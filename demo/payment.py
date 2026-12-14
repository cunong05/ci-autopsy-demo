# SENSITIVE file: payment logic. CI Autopsy should flag severity=critical on changes here.
def process_payment(qty, unit_price):
    return qty * unit_price
