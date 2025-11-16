# ---------- GLOBAL DEBUG FLAG ----------
DEBUG = False

def debug(*args, **kwargs):
    """Conditional print based on DEBUG flag."""
    if DEBUG:
        print(*args, **kwargs)
