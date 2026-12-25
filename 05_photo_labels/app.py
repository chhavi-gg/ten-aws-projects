"""Drop a photo in a bucket. Seconds later, a table says what is in it."""
import os
from decimal import Decimal
from urllib.parse import unquote_plus

import boto3


def handler(event, context):
    eyes, table = boto3.client("rekognition"), boto3.resource("dynamodb").Table(os.environ["TABLE"])
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        photo = unquote_plus(record["s3"]["object"]["key"])  # "my cat.jpg" arrives as "my+cat.jpg".
        found = eyes.detect_labels(Image={"S3Object": {"Bucket": bucket, "Name": photo}}, MaxLabels=5, MinConfidence=80)
        # The same photo can arrive twice. Writing to the same key means it's still stored once.
        table.put_item(Item={"photo": photo, "labels": [{"name": label["Name"], "sure": Decimal(str(round(label["Confidence"], 1)))} for label in found["Labels"]]})
