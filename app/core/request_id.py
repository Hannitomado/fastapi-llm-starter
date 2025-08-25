import uuid
import contextvars

# Holds the current request ID. Defaults to "-" if not set.
_request_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default="-"
)


def new_request_id() -> str:
    """Generate a new request ID."""
    return str(uuid.uuid4())


def set_request_id(value: str) -> None:
    """Set the current request ID."""
    _request_id_ctx.set(value)


def get_request_id() -> str:
    """Get the current request ID."""
    return _request_id_ctx.get()
