from demo.checkout import process_payment

def daily_report(orders):
    return {"orders": len(orders), "revenue": sum(process_payment(q, p) for q, p in orders)}
