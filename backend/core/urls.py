from __future__ import annotations

import importlib.util

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def healthcheck(_request):
    checks = {}
    try:
        from django.db import connection

        connection.ensure_connection()
        checks["db"] = True
    except Exception:
        checks["db"] = False

    try:
        import redis
        from django.conf import settings as _settings

        client = redis.Redis.from_url(_settings.CELERY_BROKER_URL, socket_timeout=2)
        client.ping()
        checks["redis"] = True
    except Exception:
        checks["redis"] = False

    healthy = all(checks.values())
    return JsonResponse(
        {"status": "ok" if healthy else "degraded", **checks},
        status=200 if healthy else 503,
    )


api_urlpatterns = [
    path("auth/", include("apps.users.api.urls")),
    path("pets/", include("apps.pets.api.urls")),
    path("claims/", include("apps.claims.api.urls")),
    path("support/claims/", include("apps.claims.api.support_urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", healthcheck, name="healthcheck"),
    path("api/", include(api_urlpatterns)),
]

if importlib.util.find_spec("drf_spectacular") is not None:
    from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    ]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
