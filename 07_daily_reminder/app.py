"""Every morning, send an email with what is due today."""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import boto3
from boto3.dynamodb.conditions import Key


def message(tasks):
    return "Due today:\n" + "\n".join(f"- {task}" for task in tasks)


def handler(event, context):
    today = datetime.now(ZoneInfo(os.environ.get("ZONE", "Asia/Kolkata"))).date().isoformat()  # Lambda's own clock is on UTC.
    table = boto3.resource("dynamodb").Table(os.environ["TABLE"])
    tasks = [item["task"] for item in table.query(KeyConditionExpression=Key("day").eq(today))["Items"]]
    if tasks:  # No tasks, no email.
        boto3.client("sns").publish(TopicArn=os.environ["TOPIC"], Subject=f"{len(tasks)} due today", Message=message(tasks))
    return {"sent": len(tasks)}
