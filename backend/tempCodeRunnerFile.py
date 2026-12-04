import boto3
import os
from dotenv import load_dotenv
from botocore.config import Config

load_dotenv()

endpoint = os.getenv("S3_ENDPOINT")
region = os.getenv("S3_REGION")
access_key = os.getenv("S3_ACCESS_KEY")
secret_key = os.getenv("S3_SECRET_KEY")
bucket_name = os.getenv("S3_BUCKET")

print("Endpoint:", repr(endpoint))
print("Region:", repr(region))
print("Bucket:", repr(bucket_name))
print("Access key length:", repr(access_key or ""))
print("Secret key length:", repr(secret_key or ""))

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,
    region_name=region,
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key
)

response = s3.list_objects_v2(Bucket=bucket_name)
print(response)