"""Upload the published policy PDFs to the Knowledge Base's real-wordings data source and ingest them.

    python v2/scripts/real_wordings.py load [--only OUT-P ...]     # split, upload and ingest part by part
    python v2/scripts/real_wordings.py text                         # PDF text layer per page -> real-text/<code>.json
    python v2/scripts/real_wordings.py ingest                       # one ingestion job, then wait
    python v2/scripts/real_wordings.py probe "query" [--code OUT-P] # retrieve and print chunk metadata

The PDFs and their manifest live outside the repo (REAL_DATA, default ../real-data/wordings).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import boto3

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "v2" / "scripts"))
from run import outputs  # noqa: E402

import pymupdf as fitz  # only to split the PDFs

# The sandbox allows 10 model requests a minute, and the KB parser sends every page of a file at once.
# So each PDF is ingested as parts of PART_PAGES pages, one ingestion job per part. A chunk never crosses
# a part boundary. Each part's metadata carries page_offset: PDF page = page_offset + KB page number + 1
# (x-amz-bedrock-kb-document-page-number counts from 0).
PART_PAGES = 6

REAL = Path(os.environ.get("REAL_DATA", ROOT.parent / "real-data" / "wordings"))

# Short names for filters and citations. Metadata values stay small: S3 Vectors caps filterable metadata.
INSURERS = {"OUT-P": "OUTsurance", "OUT-B": "OUTsurance", "MIWAY": "MiWay", "DISC": "Discovery Insure",
            "KP": "King Price", "BRYTE": "Bryte"}


def manifest() -> list[dict]:
    return json.loads((REAL / "manifest.json").read_text(encoding="utf-8"))["wordings"]


def metadata(w: dict) -> dict:
    return {"metadataAttributes": {
        "wording_code": w["code"],
        "insurer": INSURERS[w["code"]],
        "product": w["product"][:200],
        "version": w["version_or_date_in_document"][:200],
        "source_url": w["url"],
        "sha256": w["sha256"],
        "downloaded": w["downloaded"],
    }}


def parts(w: dict) -> list[tuple[str, int, bytes]]:
    src = fitz.open(REAL / w["file"])
    out = []
    for first in range(0, src.page_count, PART_PAGES):
        last = min(first + PART_PAGES, src.page_count) - 1
        doc = fitz.open()
        doc.insert_pdf(src, from_page=first, to_page=last)
        out.append((f"real/{w['code']}/p{first + 1:03d}-{last + 1:03d}.pdf", first, doc.tobytes()))
    return out


def cmd_load(session: boto3.Session, out: dict, args: argparse.Namespace) -> None:
    s3 = session.client("s3")
    have = {o["Key"] for page in s3.get_paginator("list_objects_v2").paginate(Bucket=out["PolicyBucket"], Prefix="real/")
            for o in page.get("Contents", [])}
    for w in manifest():
        if args.only and w["code"] not in args.only:
            continue
        for key, offset, body in parts(w):
            if key in have:
                continue
            meta = metadata(w)
            meta["metadataAttributes"].update({"page_offset": offset, "part": key.rsplit("/", 1)[1][:-4]})
            s3.put_object(Bucket=out["PolicyBucket"], Key=f"{key}.metadata.json",
                          Body=json.dumps(meta).encode("utf-8"), ContentType="application/json")
            s3.put_object(Bucket=out["PolicyBucket"], Key=key, Body=body, ContentType="application/pdf")
            for attempt in range(4):
                stats = ingest(session, out)
                if not stats.get("numberOfDocumentsFailed"):
                    break
                time.sleep(60)  # let the per-minute quota refill, then retry the failed part
            print(f"{key}: {stats}", flush=True)


def cmd_text(session: boto3.Session, out: dict, _args: argparse.Namespace) -> None:
    """Page text for the citation check, from the same PDFs that were ingested."""
    from claims_v3.wording import build_page_text, text_key
    s3 = session.client("s3")
    for w in manifest():
        text = build_page_text(w["code"], str(REAL / w["file"]))
        s3.put_object(Bucket=out["PolicyBucket"], Key=text_key(w["code"]), Body=text.to_json().encode("utf-8"),
                      ContentType="application/json")
        print(f"{text_key(w['code'])}: {len(text.pages)} pages")


def cmd_ingest(session: boto3.Session, out: dict, _args: argparse.Namespace) -> None:
    print(ingest(session, out, verbose=True))


def ingest(session: boto3.Session, out: dict, verbose: bool = False) -> dict:
    agent = session.client("bedrock-agent")
    ids = {"knowledgeBaseId": out["KnowledgeBaseId"], "dataSourceId": out["RealDataSourceId"]}
    job_id = agent.start_ingestion_job(**ids)["ingestionJob"]["ingestionJobId"]
    started = time.time()
    while True:
        j = agent.get_ingestion_job(**ids, ingestionJobId=job_id)["ingestionJob"]
        if j["status"] in ("COMPLETE", "FAILED", "STOPPED"):
            if verbose or j.get("failureReasons"):
                print(f"Ingestion {j['status']} in {time.time() - started:.0f} s", j.get("failureReasons", ""))
            return j.get("statistics", {}) | ({"numberOfDocumentsFailed": 1} if j["status"] != "COMPLETE" else {})
        time.sleep(10)


def cmd_probe(session: boto3.Session, out: dict, args: argparse.Namespace) -> None:
    rt = session.client("bedrock-agent-runtime")
    filt = {"andAll": [{"equals": {"key": "x-amz-bedrock-kb-data-source-id", "value": out["RealDataSourceId"]}},
                       {"equals": {"key": "wording_code", "value": args.code}}]} if args.code else \
        {"equals": {"key": "x-amz-bedrock-kb-data-source-id", "value": out["RealDataSourceId"]}}
    res = rt.retrieve(knowledgeBaseId=out["KnowledgeBaseId"], retrievalQuery={"text": args.query},
                      retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": args.k, "filter": filt}})
    for r in res["retrievalResults"]:
        meta = {k: v for k, v in r.get("metadata", {}).items() if k not in ("product", "source_url", "sha256")}
        print(f"--- score {r.get('score', 0):.3f} {json.dumps(meta, default=str)}")
        print(r["content"]["text"][:args.chars])


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    ld = sub.add_parser("load")
    ld.add_argument("--only", nargs="*")
    sub.add_parser("ingest")
    sub.add_parser("text")
    pr = sub.add_parser("probe")
    pr.add_argument("query")
    pr.add_argument("--code")
    pr.add_argument("-k", type=int, default=3)
    pr.add_argument("--chars", type=int, default=1200)
    args = p.parse_args()
    session = boto3.Session(region_name=os.environ.get("AWS_REGION", "us-east-1"))
    {"load": cmd_load, "text": cmd_text, "ingest": cmd_ingest, "probe": cmd_probe}[args.cmd](session, outputs(session), args)


if __name__ == "__main__":
    main()
