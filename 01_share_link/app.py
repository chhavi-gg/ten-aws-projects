"""Keep a file private, and share it with a link that stops working.

Real AWS:  python 01_share_link/app.py YOUR-BUCKET-NAME photo.jpg
"""
import sys
from pathlib import Path

import boto3
from botocore.config import Config


def connect():
    """Links only work when they are signed for the region the bucket is in."""
    region = boto3.session.Session().region_name or "us-east-1"
    return boto3.client("s3", region_name=region, endpoint_url=f"https://s3.{region}.amazonaws.com", config=Config(signature_version="s3v4"))


def make_bucket(s3, bucket):
    """New buckets are private. Nobody can open the files without permission."""
    region = s3.meta.region_name
    where = {} if region == "us-east-1" else {"CreateBucketConfiguration": {"LocationConstraint": region}}
    try:
        s3.create_bucket(Bucket=bucket, **where)
    except s3.exceptions.BucketAlreadyOwnedByYou:
        pass


def share(s3, bucket, path, minutes=10):
    name = Path(path).name
    s3.upload_file(str(path), bucket, name)
    return s3.generate_presigned_url("get_object", Params={"Bucket": bucket, "Key": name}, ExpiresIn=minutes * 60)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Use: python 01_share_link/app.py YOUR-BUCKET-NAME FILE")
    client = connect()
    make_bucket(client, sys.argv[1])
    print("Works for 10 minutes:\n" + share(client, *sys.argv[1:]))
