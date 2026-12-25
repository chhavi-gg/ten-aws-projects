"""Send the site folder to your bucket.

Real AWS:  deploy template.yaml first, then  python 04_website/upload.py YOUR-BUCKET-NAME
"""
import mimetypes
import sys
from pathlib import Path

import boto3

SITE = Path(__file__).parent / "site"


def upload(s3, bucket, folder=SITE):
    sent = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        name = path.relative_to(folder).as_posix()
        # Without the right type, browsers download the page instead of showing it.
        kind = mimetypes.guess_type(name)[0] or "application/octet-stream"
        s3.upload_file(str(path), bucket, name, ExtraArgs={"ContentType": kind, "CacheControl": "max-age=60"})
        sent.append((name, kind))
    return sent


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Use: python 04_website/upload.py YOUR-BUCKET-NAME")
    for name, kind in upload(boto3.client("s3"), sys.argv[1]):
        print(f"{name}  ({kind})")
