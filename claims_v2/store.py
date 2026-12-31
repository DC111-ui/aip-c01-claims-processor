"""Run artifacts in S3 and the decision ledger in DynamoDB.

Step Functions state payloads are limited to 256 KB. Agent traces and outputs can exceed that in a
multi-step chain, so every state writes its full output to S3 and passes on only the object key,
its SHA-256 and a small summary. The ledger stores the keys and hashes, never the claim text.

    runs/<run_id>/<claim_id>/<state>.json      full state output (KMS-encrypted bucket)
    ledger item  pk = <run_id>#<claim_id>      sk = <nanosecond clock>#<state>
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from .documents import sha256


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def to_dynamo(value: Any) -> Any:
    """Floats become Decimal (DynamoDB has no float type); empty strings are kept."""
    return json.loads(json.dumps(value, default=str), parse_float=Decimal)


def from_dynamo(value: Any) -> Any:
    def default(o: Any) -> Any:
        if isinstance(o, Decimal):
            return int(o) if o == o.to_integral_value() else float(o)
        raise TypeError(type(o))
    return json.loads(json.dumps(value, default=default))


class RunStore:
    def __init__(self, s3: Any, table: Any, bucket: str) -> None:
        self.s3 = s3
        self.table = table
        self.bucket = bucket

    # S3 -------------------------------------------------------------------------------------
    def get_text(self, key: str) -> str:
        return self.s3.get_object(Bucket=self.bucket, Key=key)["Body"].read().decode("utf-8")

    def get_json(self, key: str) -> Any:
        return json.loads(self.get_text(key))

    def put_text(self, key: str, text: str, content_type: str = "text/plain; charset=utf-8") -> dict[str, str]:
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=text.encode("utf-8"), ContentType=content_type)
        return {"key": key, "sha256": sha256(text)}

    def put_json(self, key: str, obj: Any) -> dict[str, str]:
        return self.put_text(key, json.dumps(obj, indent=2, default=str), "application/json")

    def artifact(self, ref: dict[str, str], state: str, obj: Any) -> dict[str, str]:
        return self.put_json(f"runs/{ref['run_id']}/{ref['claim_id']}/{state}.json", obj)

    def list_keys(self, prefix: str) -> list[str]:
        keys: list[str] = []
        for page in self.s3.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=prefix):
            keys += [o["Key"] for o in page.get("Contents", [])]
        return keys

    # Ledger ---------------------------------------------------------------------------------
    def record(self, ref: dict[str, str], state: str, **attrs: Any) -> dict[str, Any]:
        at = now_iso()
        # The sort key is a nanosecond clock, so steps stay in order even within one millisecond.
        item = {"pk": f"{ref['run_id']}#{ref['claim_id']}", "sk": f"{time.time_ns():020d}#{state}",
                "run_id": ref["run_id"], "claim_id": ref["claim_id"], "state": state, "at": at}
        item.update({k: v for k, v in attrs.items() if v is not None})
        self.table.put_item(Item=to_dynamo(item))
        return item

    def history(self, ref: dict[str, str]) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        kwargs: dict[str, Any] = {"KeyConditionExpression": "pk = :pk",
                                  "ExpressionAttributeValues": {":pk": f"{ref['run_id']}#{ref['claim_id']}"}}
        while True:
            page = self.table.query(**kwargs)
            items += page.get("Items", [])
            if "LastEvaluatedKey" not in page:
                return from_dynamo(items)
            kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]

    def put_token(self, review_id: str, token: str, ref: dict[str, str], review_input: str = "") -> None:
        self.table.put_item(Item={"pk": f"review#{review_id}", "sk": "token", "task_token": token,
                                  "run_id": ref["run_id"], "claim_id": ref["claim_id"],
                                  "review_input": review_input, "at": now_iso()})

    def get_token(self, review_id: str) -> dict[str, Any] | None:
        return self.table.get_item(Key={"pk": f"review#{review_id}", "sk": "token"}).get("Item")

    def take_token(self, review_id: str) -> dict[str, Any] | None:
        """Delete and return the waiting task token. Only one caller can take it."""
        out = self.table.delete_item(Key={"pk": f"review#{review_id}", "sk": "token"}, ReturnValues="ALL_OLD")
        return out.get("Attributes")

    def pending_reviews(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        kwargs: dict[str, Any] = {"FilterExpression": "begins_with(pk, :p) AND sk = :t",
                                  "ExpressionAttributeValues": {":p": "review#", ":t": "token"},
                                  "ProjectionExpression": "pk, run_id, claim_id, review_input, #at",
                                  "ExpressionAttributeNames": {"#at": "at"}}
        while True:
            page = self.table.scan(**kwargs)
            items.extend(page.get("Items", []))
            if "LastEvaluatedKey" not in page:
                break
            kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]
        for i in items:
            i["review_id"] = i.pop("pk").removeprefix("review#")
        return sorted(items, key=lambda i: i.get("at", ""))
