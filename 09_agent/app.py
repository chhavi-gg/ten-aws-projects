"""An agent that checks stock and places an order, but only after you say yes.

Real AWS:  python 09_agent/app.py "Get me two blue notebooks"
"""
import os
import sys

import boto3

MODEL = os.environ.get("MODEL", "global.amazon.nova-2-lite-v1:0")
STOCK = {"blue notebook": {"left": 5, "price": 120}, "red pen": {"left": 0, "price": 15}}
LIMIT = 6


def check_stock(item):
    return STOCK.get(item.lower().rstrip("s"), {"error": f"We don't sell {item}"})


def place_order(item, count):
    found = check_stock(item)
    if "error" in found or not 1 <= count <= found["left"]:
        return {"error": "Not enough in stock"}  # The model can be wrong, so the tool checks again.
    return {"ordered": count, "item": item, "total": count * found["price"]}


def spec(name, description, **properties):
    return {"toolSpec": {"name": name, "description": description, "inputSchema": {"json": {"type": "object", "properties": properties, "required": list(properties)}}}}


TOOLS = {"check_stock": check_stock, "place_order": place_order}
ASK_FIRST = {"place_order"}
SPECS = {"tools": [spec("check_stock", "How many are left, and the price in rupees.", item={"type": "string"}),
                   spec("place_order", "Order an item.", item={"type": "string"}, count={"type": "integer"})]}


def use(tool, allow):
    name, values = tool["name"], tool["input"]
    if name not in TOOLS:
        return {"error": "There is no such tool"}
    if name in ASK_FIRST and not allow(name, values):
        return {"error": "The person said no. Don't try again."}
    try:
        return TOOLS[name](**values)
    except (TypeError, AttributeError):
        return {"error": "Wrong inputs for this tool"}


def agent(bedrock, goal, allow, show=lambda line: None):
    messages = [{"role": "user", "content": [{"text": goal}]}]
    for _ in range(LIMIT):
        reply = bedrock.converse(modelId=MODEL, messages=messages, toolConfig=SPECS, inferenceConfig={"maxTokens": 500},
                                 system=[{"text": "You help people order stationery. Always check stock before you order."}])
        message = reply["output"]["message"]
        messages.append(message)
        tools = [part["toolUse"] for part in message["content"] if "toolUse" in part]
        if not tools:
            return "".join(part.get("text", "") for part in message["content"])
        results = []
        for tool in tools:
            result = use(tool, allow)
            show(f"  {tool['name']}({', '.join(f'{k}={v}' for k, v in tool['input'].items())}) -> {result}")
            results.append({"toolResult": {"toolUseId": tool["toolUseId"], "content": [{"json": result}]}})
        messages.append({"role": "user", "content": results})
    return "I stopped because it was taking too many steps."


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # So emoji also work when you save the output to a file on Windows.
    yes = lambda name, values: input(f"  {name} {values}: allow it? (y/n) ").strip().lower() == "y"
    print(agent(boto3.client("bedrock-runtime"), sys.argv[1] if len(sys.argv) > 1 else "Get me two blue notebooks", yes, print))
