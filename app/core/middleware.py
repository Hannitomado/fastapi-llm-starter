from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.request_id import get_request_id, new_request_id, set_request_id


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to assign a unique request ID to each incoming HTTP request."""

    header_name = "X-Request-ID"

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # Read incoming header if any, else create a new one
        rid = request.headers.get(self.header_name) or new_request_id()
        set_request_id(rid)

        # Proceed with the request
        response = await call_next(request)

        # Return it back so clients can correlate
        response.headers[self.header_name] = get_request_id()
        return response
