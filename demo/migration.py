# SENSITIVE file: schema migration with feature flag.
FEATURE_FLAG = {"express_migration": False}

def migration_enabled(name):
    return bool(FEATURE_FLAG.get(name, False))

def run_migration(steps):
    if not migration_enabled("express_migration"):
        return "skipped (flag off)"
    return [s() for s in steps]
