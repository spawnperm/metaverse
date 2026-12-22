"""CLI-обёртки: тонкий слой над ядром wiki_core."""


def cli_command(name: str):
    """Decorator: register CLI invocation in metrics registry before execution."""
    import functools

    from ..metrics import get_metrics

    def decorator(fn):
        @functools.wraps(fn)
        def wrapped(*args, **kwargs):
            get_metrics().increment(f"cli_{name}_calls")
            return fn(*args, **kwargs)

        return wrapped

    return decorator
