import os
import json
import boto3
from persistance import S3PayloadStorage, PayloadStorage
import logging

logger = logging.getLogger("app")

def get_storage_backend() -> PayloadStorage:
    """
    Factory function to get the appropriate storage backend based on configuration.
    
    Returns:
        Configured storage backend instance
    """    
    bucket_name = os.getenv("S3_BUCKET_NAME")
    aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_region = os.getenv("AWS_REGION", "us-east-1")
    prefix = os.getenv("S3_PREFIX", "payloads/")

    return S3PayloadStorage(
        bucket_name=bucket_name,
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key,
        aws_region=aws_region,
        prefix=prefix,
    )


def get_secret_value(secret_name: str, secret_key: str) -> str:
    # Check if we're in test mode
    if os.getenv("TEST_MODE") == "true":
        return "mock-openai-api-key"

    secret_name = "dev/openai-api-ket"
    region_name = os.getenv("AWS_REGION", "us-east-1")

    # Create a Secrets Manager client
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    get_secret_response = client.get_secret_value(SecretId=secret_name)

    if "SecretString" in get_secret_response:
        secret_dict = json.loads(get_secret_response['SecretString'])

    secret_value = secret_dict[secret_key]
    return secret_value



# Environment variable documentation
ENV_VARS = {
    "DATA_DIRECTORY": "Directory for file storage (default: /code/data)",
    "S3_BUCKET_NAME": "S3 bucket name for S3 storage",
    "AWS_ACCESS_KEY_ID": "AWS access key ID",
    "AWS_SECRET_ACCESS_KEY": "AWS secret access key", 
    "AWS_REGION": "AWS region (default: us-east-1)",
    "S3_PREFIX": "S3 key prefix for stored objects (default: payloads/)"
}