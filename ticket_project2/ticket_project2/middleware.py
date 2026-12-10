import logging
import time

from django.core.exceptions import PermissionDenied
from django.http import Http404

logger = logging.getLogger("ticket_project.requests")


class RequestLoggingMiddleware:
    """Log one line per request: method, path, status, duration, user and IP."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.perf_counter()

        response = self.get_response(request)

        duration_ms = (time.perf_counter() - start) * 1000
        status = response.status_code
        if status >= 500:
            level = logging.ERROR
        elif status >= 400:
            level = logging.WARNING
        else:
            level = logging.INFO

        logger.log(
            level,
            "%s %s %s %.1fms user=%s ip=%s",
            request.method,
            request.get_full_path(),
            status,
            duration_ms,
            self._username(request),
            request.META.get("REMOTE_ADDR", "-"),
        )
        return response

    def process_exception(self, request, exception):
        """Record the traceback of unhandled view errors, then let Django return its 500."""
        if isinstance(exception, (Http404, PermissionDenied)):
            return None 
        logger.error(
            "%s %s unhandled %s",
            request.method,
            request.get_full_path(),
            type(exception).__name__,
            exc_info=exception,
        )
        return None

    @staticmethod
    def _username(request):
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            return user.get_username()
        return "anonymous"
