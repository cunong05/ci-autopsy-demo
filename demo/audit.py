import json, logging

def audit_event(event, meta):
    logging.info("AUDIT %s", json.dumps({"event": event, "meta": meta}))
