from rest_framework import serializers


class ErrorResponseSerializer(serializers.Serializer):
    code = serializers.CharField(help_text="Machine-readable error code")
    message = serializers.CharField(help_text="Human-readable error message")
    details = serializers.DictField(
        child=serializers.ListField(child=serializers.CharField()),
        help_text="Optional field-specific error details",
        required=False,
    )
