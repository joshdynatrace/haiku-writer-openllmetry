"""Haiku writer — instrumented with Traceloop OpenLLMetry.

This is the "before" state for the OpenLLMetry -> OpenInference migration video.
It follows the setup from the Dynatrace OpenLLMetry docs: Traceloop.init() with
the Dynatrace OTLP endpoint, which creates the TracerProvider and exporters for us.
"""
import os
import uuid

import boto3
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import workflow

# Dynatrace only accepts delta temporality for OTLP metrics.
os.environ.setdefault("OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE", "delta")


def setup_instrumentation() -> None:
    Traceloop.init(
        app_name=os.environ.get("OTEL_SERVICE_NAME", "haiku-writer-openllmetry"),
        api_endpoint=os.environ["DT_ENDPOINT"].rstrip("/") + "/api/v2/otlp",
        headers={"Authorization": f"Api-Token {os.environ['DT_API_TOKEN']}"},
        disable_batch=True,
    )


_SYSTEM_PROMPT = (
    "You are a haiku poet. Write a haiku (5-7-5 syllables) about the given "
    "topic. Reply with only the haiku, no extra text."
)

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = boto3.client(
            "bedrock-runtime",
            region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
        )
    return _client


@workflow(name="write_haiku")
def write_haiku(topic: str) -> str:
    Traceloop.set_association_properties({"session_id": str(uuid.uuid4())})
    response = _get_client().converse(
        modelId=os.environ.get("BEDROCK_MODEL_ID", "us.anthropic.claude-haiku-4-5-20251001-v1:0"),
        system=[{"text": _SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": f"Topic: {topic}"}]}],
        inferenceConfig={"temperature": 1.0, "maxTokens": 2000},
    )
    content = response["output"]["message"]["content"]
    return content[0]["text"] if content else ""


def main():
    setup_instrumentation()
    print("=== Haiku Writer (OpenLLMetry) ===\n")
    while True:
        topic = input("Topic [q to quit]: ").strip()
        if topic.lower() == "q":
            break
        print("\n" + write_haiku(topic) + "\n")


if __name__ == "__main__":
    main()
