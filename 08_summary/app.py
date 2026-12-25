"""Ask an AI model on AWS to shorten a text.

Real AWS:  python 08_summary/app.py notes.txt
"""
import os
import sys
from pathlib import Path

import boto3

MODEL = os.environ.get("MODEL", "global.amazon.nova-2-lite-v1:0")


def summarise(bedrock, text, model=MODEL):
    reply = bedrock.converse(
        modelId=model,
        system=[{"text": "Summarise the text in three short bullet points. Use only what the text says."}],
        messages=[{"role": "user", "content": [{"text": text[:20000]}]}],  # You pay by length, so set a limit.
        inferenceConfig={"maxTokens": 300, "temperature": 0.2})
    words = "".join(part.get("text", "") for part in reply["output"]["message"]["content"])
    return words, reply["usage"]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # So emoji also work when you save the output to a file on Windows.
    if len(sys.argv) != 2:
        sys.exit("Use: python 08_summary/app.py FILE.txt")
    summary, usage = summarise(boto3.client("bedrock-runtime"), Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(f"{summary}\n\nTokens: {usage['inputTokens']} in, {usage['outputTokens']} out")
