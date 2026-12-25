"""An API with no server to look after. It works out how to split a bill."""
import json
from decimal import ROUND_UP, Decimal, InvalidOperation


def answer(status, body):
    return {"statusCode": status, "headers": {"Content-Type": "application/json"}, "body": json.dumps(body)}


def handler(event, context):
    query = event.get("queryStringParameters") or {}
    try:
        total, people = Decimal(query["total"]), int(query["people"])
    except (KeyError, ValueError, InvalidOperation):
        return answer(400, {"error": "Add ?total=1200&people=5 to the address"})
    if not (total.is_finite() and 0 < total <= 10_000_000 and 0 < people <= 1000):
        return answer(400, {"error": "Use a total above 0 and between 1 and 1000 people"})
    return answer(200, {"each": str((total / people).quantize(Decimal("0.01"), ROUND_UP))})
