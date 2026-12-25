"""Try any project on a pretend AWS, on your own computer:  python try_projects.py 1

No account, no cost. Nothing here can reach the real AWS.
"""
import importlib.util
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

HERE = Path(__file__).parent
os.environ.update(AWS_ACCESS_KEY_ID="practice", AWS_SECRET_ACCESS_KEY="practice", AWS_SESSION_TOKEN="practice", AWS_DEFAULT_REGION="ap-south-1")
os.environ.pop("AWS_PROFILE", None)

try:
    import boto3
    from moto import mock_aws
except ImportError:
    sys.exit("First run: python -m pip install -r requirements.txt")


def load(folder, file="app"):
    spec = importlib.util.spec_from_file_location(f"{folder}_{file}", HERE / folder / f"{file}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def table(name, *keys):
    os.environ["TABLE"] = name
    return boto3.resource("dynamodb").create_table(
        TableName=name, BillingMode="PAY_PER_REQUEST", KeySchema=[{"AttributeName": key, "KeyType": kind} for key, kind in zip(keys, ["HASH", "RANGE"])],
        AttributeDefinitions=[{"AttributeName": key, "AttributeType": "S"} for key in keys])


class PracticeModel:
    """Stands in for the AI model. Its replies are written here, in the same shape as real ones."""

    def __init__(self, *replies):
        self.replies, self.seen = list(replies), []

    def converse(self, **request):
        self.seen.append(json.loads(json.dumps(request)))
        reply = self.replies.pop(0)
        content = [{"text": reply}] if isinstance(reply, str) else [{"toolUse": {"toolUseId": f"t{len(self.seen)}", "name": reply[0], "input": reply[1]}}]
        return {"output": {"message": {"role": "assistant", "content": content}}, "usage": {"inputTokens": 60, "outputTokens": 30}}


def one():
    app = load("01_share_link")
    s3 = app.connect()
    app.make_bucket(s3, "practice-bucket")
    link = app.share(s3, "practice-bucket", HERE / "README.md")
    print(f"README.md is stored and private. This link would work for 10 minutes:\n{link[:110]}...")


def two():
    app = load("02_notes")
    mine = app.open_table(boto3.resource("dynamodb"))
    for number, text in enumerate(["Book the hall", "Charge the headsets"], 1):
        app.add(mine, "me", text, number)
    app.add(mine, "someone else", "A private note", 3)
    print("My notes, newest first:", *app.notes(mine, "me"), sep="\n- ")


def three():
    app = load("03_first_api")
    for query in [{"total": "1000", "people": "3"}, {"total": "lots"}]:
        reply = app.handler({"queryStringParameters": query}, None)
        print(query, "->", reply["statusCode"], reply["body"])


def four():
    app, s3 = load("04_website", "upload"), boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="practice-site")
    for name, kind in app.upload(s3, "practice-site"):
        print(f"uploaded {name} as {kind}")
    print("Open 04_website/site/index.html to see the page.")


def five():
    app, labels = load("05_photo_labels"), table("labels", "photo")
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="photos")
    s3.put_object(Bucket="photos", Key="my street.jpg", Body=b"a photo")
    app.handler({"Records": [{"s3": {"bucket": {"name": "photos"}, "object": {"key": "my+street.jpg"}}}]}, None)
    saved = labels.get_item(Key={"photo": "my street.jpg"})["Item"]
    print("my street.jpg:", ", ".join(f"{label['name']} ({label['sure']}%)" for label in saved["labels"]), "\nThese labels are the pretend AWS's fixed example, not a real look at a photo.")


def six():
    app, saved = load("06_order_queue"), table("orders", "id")
    bodies = ['{"id": "A1", "item": "notebook", "count": 2}', "not an order", '{"id": "A1", "item": "notebook", "count": 2}', '{"id": "A2", "item": "pen", "count": 1}']
    reply = app.handler({"Records": [{"messageId": str(n), "body": body} for n, body in enumerate(bodies, 1)]}, None)
    print(f"Saved: {sorted(item['id'] for item in saved.scan()['Items'])}. Back to the queue: {[f['itemIdentifier'] for f in reply['batchItemFailures']]}")


def seven():
    app, tasks = load("07_daily_reminder"), table("tasks", "day", "task")
    os.environ["TOPIC"] = boto3.client("sns").create_topic(Name="mail")["TopicArn"]
    print("No tasks:", app.handler({}, None))
    for task in ["Book the hall", "Charge the headsets"]:
        tasks.put_item(Item={"day": datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat(), "task": task})
    print("Two tasks:", app.handler({}, None), "\n\nThe email:\n" + app.message(["Book the hall", "Charge the headsets"]))


def eight():
    model = PracticeModel("- The lab lends headsets for three days.\n- A student card is needed.\n- They must come back charged.")
    text, usage = load("08_summary").summarise(model, "The lab lends headsets for three days with a student card. Return them charged.")
    print(f"{text}\n\nTokens: {usage['inputTokens']} in, {usage['outputTokens']} out (a written example, not a real model)")


def nine():
    model = PracticeModel(("check_stock", {"item": "blue notebook"}), ("place_order", {"item": "blue notebook", "count": 2}), "Done. Two blue notebooks, ₹240 in total.")
    print("Get me two blue notebooks")
    print(load("09_agent").agent(model, "Get me two blue notebooks", lambda *_: True, print), "\n(The model's words are a written example. The tools really ran.)")


def ten():
    app = load("10_help_desk")
    table("count", "day")
    os.environ["PER_DAY"] = "2"
    model, real = PracticeModel("The lab opens at 10 in the morning. [1]", "NONE"), boto3.client
    with mock.patch.object(boto3, "client", lambda name, **more: model if name == "bedrock-runtime" else real(name, **more)):
        for question in ["When does the lab open?", "Who won the match?", "One more?"]:
            reply = app.handler({"requestContext": {"http": {"method": "POST"}}, "body": json.dumps({"question": question})}, None)
            print(f"{question}\n  {reply['statusCode']} {reply['body']}")


ALL = [one, two, three, four, five, six, seven, eight, nine, ten]

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in map(str, range(1, 11)):
        sys.exit("Choose a project from 1 to 10, such as: python try_projects.py 1")
    sys.stdout.reconfigure(encoding="utf-8")
    with mock_aws():
        ALL[int(sys.argv[1]) - 1]()
