from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


class PrivateMediaStorage(S3Boto3Storage):
    bucket_name = (
        "dev-bs-s33-38294684913" if settings.DEBUG else "bs-s33-88444666337"
    )
    location = ""
