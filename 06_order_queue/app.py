"""Take orders from a queue. A bad one doesn't stop the rest, and nothing is lost or handled twice."""
import json
import os

import boto3
from botocore.exceptions import ClientError


def save(table, order):
    if not order.get("id") or not isinstance(order.get("count"), int) or order["count"] < 1:
        raise ValueError("The order has no id or no count")
    try:
        table.put_item(Item={"id": order["id"], "item": order.get("item", ""), "count": order["count"]}, ConditionExpression="attribute_not_exists(id)")
    except ClientError as error:
        if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
        print(f"Order {order['id']} came twice, saved once")  # Queues can deliver a message more than once.


def handler(event, context):
    table, failed = boto3.resource("dynamodb").Table(os.environ["TABLE"]), []
    for record in event["Records"]:
        try:
            save(table, json.loads(record["body"]))
        except Exception as problem:  # Keep going. Only this message goes back to the queue.
            print(f"Message {record['messageId']} failed: {problem}")
            failed.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failed}
