"""A help desk that answers from your own facts, shows its source, and can't run up a big bill."""
import base64
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

HERE = Path(__file__).parent
FACTS = json.loads((HERE / "facts.json").read_text(encoding="utf-8"))
MODEL = os.environ.get("MODEL", "global.amazon.nova-2-lite-v1:0")
RULES = "Answer the question using only these facts. End with the number of the fact you used, like [2]. If no fact answers it, reply only with NONE.\n\n"


def answer(status, body, kind="application/json"):
    return {"statusCode": status, "headers": {"Content-Type": kind}, "body": body if isinstance(body, str) else json.dumps(body)}


def within_limit(table, now):
    """Adds one to today's count, unless the day is full. Safe even when many people ask at once."""
    try:
        table.update_item(Key={"day": now.date().isoformat()}, UpdateExpression="ADD questions :one SET expires = :end",
                          ConditionExpression="attribute_not_exists(questions) OR questions < :limit",
                          ExpressionAttributeValues={":one": 1, ":limit": int(os.environ.get("PER_DAY", 100)), ":end": int(now.timestamp()) + 172800})
        return True
    except ClientError as error:
        if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return False
        raise


def ask(bedrock, question):
    listed = "\n".join(f"[{n}] {fact}" for n, fact in enumerate(FACTS, 1))
    reply = bedrock.converse(modelId=MODEL, system=[{"text": RULES + listed}], messages=[{"role": "user", "content": [{"text": question}]}],
                             inferenceConfig={"maxTokens": 200, "temperature": 0})
    text = "".join(part.get("text", "") for part in reply["output"]["message"]["content"])
    source = next((n for n in range(1, len(FACTS) + 1) if f"[{n}]" in text), None)
    if not source:  # No source, no answer.
        return {"text": "I don't know that one. Please ask a person.", "source": None}
    return {"text": text.replace(f"[{source}]", "").strip(), "source": FACTS[source - 1]}


def handler(event, context):
    if event["requestContext"]["http"]["method"] == "GET":
        return answer(200, (HERE / "page.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
    try:
        raw = event.get("body") or ""
        question = json.loads(base64.b64decode(raw) if event.get("isBase64Encoded") else raw)["question"].strip()
    except (ValueError, KeyError, TypeError, AttributeError):
        return answer(400, {"error": "Send a question"})
    if not 3 <= len(question) <= 300:
        return answer(400, {"error": "Write between 3 and 300 letters"})
    if not within_limit(boto3.resource("dynamodb").Table(os.environ["TABLE"]), datetime.now(timezone.utc)):
        return answer(429, {"error": "That's all for today. Try again tomorrow."})
    try:
        return answer(200, ask(boto3.client("bedrock-runtime"), question))
    except ClientError as problem:
        print(problem)  # Details go to the log, not to the visitor.
        return answer(502, {"error": "The model didn't answer. Try again."})
