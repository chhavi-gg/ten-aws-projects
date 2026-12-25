"""Notes that are still there tomorrow.

Real AWS:  python 02_notes/app.py add "Book the hall"     then     python 02_notes/app.py list
"""
import sys
import time

import boto3
from boto3.dynamodb.conditions import Key


def open_table(db, name="ten-aws-notes"):
    try:
        table = db.create_table(
            TableName=name, BillingMode="PAY_PER_REQUEST",  # Pay for each use, nothing while it sits still.
            KeySchema=[{"AttributeName": "person", "KeyType": "HASH"}, {"AttributeName": "time", "KeyType": "RANGE"}],
            AttributeDefinitions=[{"AttributeName": "person", "AttributeType": "S"}, {"AttributeName": "time", "AttributeType": "N"}])
        table.wait_until_exists()
    except db.meta.client.exceptions.ResourceInUseException:
        table = db.Table(name)
    return table


def add(table, person, text, now=None):
    table.put_item(Item={"person": person, "time": now or time.time_ns(), "text": text})


def notes(table, person, count=20):
    """Query reads one person's notes. Scan would read everybody's, and you'd pay for all of it."""
    found = table.query(KeyConditionExpression=Key("person").eq(person), ScanIndexForward=False, Limit=count)
    return [item["text"] for item in found["Items"]]


if __name__ == "__main__":
    mine = open_table(boto3.resource("dynamodb"))
    if len(sys.argv) == 3 and sys.argv[1] == "add":
        add(mine, "me", sys.argv[2])
    print("\n".join(f"- {text}" for text in notes(mine, "me")) or 'Nothing yet. Try: python 02_notes/app.py add "Hello"')
