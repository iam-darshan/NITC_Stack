import boto3
import os
from dotenv import load_dotenv
from botocore.config import Config

load_dotenv(override=True)

endpoint = os.getenv("S3_ENDPOINT")
region = os.getenv("S3_REGION")
access_key = os.getenv("S3_ACCESS_KEY")
secret_key = os.getenv("S3_SECRET_KEY")
bucket_name = os.getenv("S3_BUCKET")


s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,
    region_name=region,
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "path"}
    )
)

response = s3.list_objects_v2(Bucket=bucket_name)

def upload_file(file,id):
    s3.upload_fileobj(
        Fileobj = file.file,
        Bucket = bucket_name,
        Key = f"{id}.pdf",
        ExtraArgs={"ContentType": "application/pdf"}
    )

def download_file(material):
    url = s3.generate_presigned_url(
        ClientMethod="get_object",
        Params={
            "Bucket":bucket_name,
            "Key":f"{material["id"]}.pdf"
        },
        ExpiresIn = 3600
    )

    print(url)

def generate_file_url(material, disposition):
    url = s3.generate_presigned_url(
        ClientMethod = "get_object",
        Params = {
            "Bucket" : bucket_name,
            "Key" : f"{material["id"]}.pdf",
            "ResponseContentDisposition" : f'{disposition}; filename="{material["title"]}.pdf"'
        },
        ExpiresIn = 3600
        )
    return url

def delete_file(id):
    s3.delete_object(
        Bucket = bucket_name,
        Key = f"{id}.pdf"
    )