from rest_framework.exceptions import Throttled
from rest_framework.test import APIRequestFactory, APITestCase
from rest_framework.views import APIView

from core.api.exception_handler import custom_exception_handler


class ExceptionHandlerTests(APITestCase):
    def test_throttled_response_includes_retry_after(self):
        factory = APIRequestFactory()
        request = factory.get("/")
        exc = Throttled(wait=60)
        context = {"view": APIView(), "args": (), "kwargs": {}, "request": request}
        response = custom_exception_handler(exc, context)
        self.assertIsNotNone(response)
        self.assertEqual(response.status_code, 429)  # type: ignore
        self.assertEqual(response["Retry-After"], "60")  # type: ignore
        self.assertEqual(response.data["code"], "throttled")  # type: ignore
