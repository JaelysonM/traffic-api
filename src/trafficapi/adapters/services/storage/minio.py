import os
import json
import boto3
from src.trafficapi.domain.ports.services.storage import (
    StorageServiceInterface,
)
from src.trafficapi.config.settings import settings
from src.trafficapi.domain.shared.file import (
    bytes_to_named_temporary_file,
)


class MinIOStorageService(StorageServiceInterface):
    def __init__(self):
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.STORAGE_ENDPOINT_URL,
            aws_access_key_id=settings.STORAGE_ACCESS_KEY,
            aws_secret_access_key=settings.STORAGE_SECRET_KEY,
        )
        self.set_public_folder_policy()

    def set_public_folder_policy(
        self, folder_name: str = "public"
    ):
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "PublicRead",
                    "Effect": "Allow",
                    "Principal": "*",
                    "Action": ["s3:GetObject"],
                    "Resource": [
                        f"arn:aws:s3:::{settings.STORAGE_BUCKET}/{folder_name}/*"
                    ],
                }
            ],
        }
        self.client.put_bucket_policy(
            Bucket=settings.STORAGE_BUCKET,
            Policy=json.dumps(policy),
        )

    def upload(
        self,
        path: str,
        content: bytes = None,
        temp_file_path: str = None,
        public: bool = False,
    ):
        if temp_file_path is None and content is not None:
            temp_file_path = bytes_to_named_temporary_file(
                content, path
            )

        if temp_file_path is None:
            raise Exception(
                "Cannot upload empty file or content"
            )

        extra_args = {}

        content_type_map = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "gif": "image/gif",
            "pdf": "application/pdf",
            "json": "application/json",
        }

        ext = path.split(".")[-1].lower()
        if ext in content_type_map:
            extra_args["ContentType"] = content_type_map[
                ext
            ]

        if public:
            extra_args["ACL"] = "public-read"
            path = f"public/{path}"

        self.client.upload_file(
            temp_file_path,
            settings.STORAGE_BUCKET,
            path,
            ExtraArgs=extra_args if extra_args else None,
        )

        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

        return path

    def get(self, path: str, expires: int = None):
        if not expires:
            return f"{settings.STORAGE_ENDPOINT_URL}/{settings.STORAGE_BUCKET}/{path}"

        return self.client.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": settings.STORAGE_BUCKET,
                "Key": path,
            },
            ExpiresIn=expires,
        )

    def delete(self, path: str):
        self.client.delete_object(
            Bucket=settings.STORAGE_BUCKET,
            Key=path,
        )
