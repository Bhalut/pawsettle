from __future__ import annotations

import hashlib

from django.utils.cache import patch_vary_headers
from rest_framework.request import Request
from rest_framework.response import Response


class CacheHeaderMixin:
    """
    DRF view mixin that adds HTTP caching headers to GET responses.

    Behaviour:
    - GET  → ``Cache-Control: private, no-cache`` + ``ETag`` + ``Vary: Authorization``
    - POST / PATCH / PUT / DELETE → ``Cache-Control: no-store``

    When the client sends ``If-None-Match`` with a matching ETag the view
    returns **304 Not Modified** with an empty body, saving serialisation
    cost and bandwidth.
    """

    def finalize_response(self, request: Request, response: Response, *args, **kwargs) -> Response:
        response = super().finalize_response(request, response, *args, **kwargs)  # type: ignore[misc]

        if request.method == "GET" and 200 <= response.status_code < 300:
            # Force the renderer to produce content so we can hash it.
            if getattr(response, "accepted_renderer", None):
                response.render()

            etag = self._compute_etag(response)
            response["Cache-Control"] = "private, no-cache"
            response["ETag"] = etag
            patch_vary_headers(response, ["Authorization"])

            client_etag = request.META.get("HTTP_IF_NONE_MATCH")
            if client_etag and client_etag == etag:
                response.status_code = 304
                response.content = b""

        elif request.method in ("POST", "PATCH", "PUT", "DELETE"):
            response["Cache-Control"] = "no-store"

        return response

    @staticmethod
    def _compute_etag(response: Response) -> str:
        content = response.content if hasattr(response, "content") else b""
        digest = hashlib.md5(content, usedforsecurity=False).hexdigest()
        return f'"{digest}"'
