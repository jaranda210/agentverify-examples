#!/usr/bin/env python3
"""AgentVerify V4 vendor intake: one record at a time, with human review."""
import argparse
import csv
import http.client
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import example

MAX_BYTES = 2_000_000
FIELDS = ("vendor_id", "name", "city", "state")

def load_rows(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        if os.fstat(f.fileno()).st_size > MAX_BYTES:
            raise ValueError("CSV too large")
        reader = csv.DictReader(f)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("Expected exactly vendor_id,name,city,state")
        rows = {}
        for row in reader:
            if len(rows) >= 1000 or None in row or any(type(row.get(k)) is not str for k in FIELDS):
                raise ValueError("Invalid CSV row or more than 1,000 rows")
            row = {k: row[k].strip() for k in FIELDS}
            ref = row["vendor_id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", ref) or ref in rows:
                raise ValueError("Invalid or duplicate vendor_id")
            if not (0 < len(row["name"]) <= 160 and 0 < len(row["city"]) <= 100
                    and re.fullmatch(r"[A-Z]{2}", row["state"])
                    and not any(ord(ch) < 32 for k in FIELDS for ch in row[k])):
                raise ValueError("Invalid business fields; use a two-letter US state")
            rows[ref] = row
        if not rows:
            raise ValueError("CSV is empty")
        return rows

def body_for(path, ref):
    row = load_rows(path).get(ref)
    if row is None:
        raise ValueError("Selected vendor_id not found")
    return example.standard_body(row["name"], row["city"], row["state"])

def classify(data):
    """Untrusted API response: every result remains subject to human review."""
    hold = "HOLD_INCOMPLETE_OR_UNCERTAIN"
    result = {"assessment": None, "job_state": None, "evidence_count": None,
              "conflict_count": None, "review_lane": hold,
              "human_review_required": True, "decision": "MANUAL_REVIEW_REQUIRED"}
    if not isinstance(data, dict) or data.get("api_version") != "4":
        return result
    job = data.get("job")
    if not isinstance(job, dict):
        return result
    state = job.get("state")
    if state in ("complete", "queued", "running", "failed"):
        result["job_state"] = state
    if state != "complete" or job.get("error_code") is not None:
        return result
    assessment = job.get("result")
    if not isinstance(assessment, dict):
        return result
    status = assessment.get("status")
    if isinstance(status, str) and status in ("PROCEED", "CAUTION", "REVIEW", "UNKNOWN"):
        result["assessment"] = status
    evidence, conflicts = assessment.get("evidence"), assessment.get("conflicts")
    if not (isinstance(evidence, list) and isinstance(conflicts, list)):
        return result
    if not all(isinstance(x, dict) and x for x in evidence):
        return result
    result.update(evidence_count=len(evidence), conflict_count=len(conflicts))
    if conflicts:
        result["review_lane"] = "HOLD_CONFLICT_REVIEW"
    elif status == "PROCEED" and evidence:
        result["review_lane"] = "STANDARD_HUMAN_REVIEW"
    return result

def read_response(path):
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Response exceeds size limit")
    return json.loads(raw)

def display(ref, data, origin):
    print(json.dumps({"vendor_id": ref, "origin": origin, **classify(data)},
                     indent=2))

def execute_one(body, host, key, output, client=None):
    """Explicitly called only after the command-line execute gate. Never retries."""
    example.host_value(host)
    if not key or "\r" in key or "\n" in key:
        raise ValueError("Set your own RapidAPI key first")
    dst = Path(output).expanduser().absolute()
    parent = dst.parent.resolve(strict=True)
    real = parent / dst.name
    if ROOT == real or ROOT in real.parents:
        raise ValueError("Save real responses outside the public repository")
    # Reserve a new private file before spending a request. Never overwrite.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(real, flags, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        response = (client or example.request)(host, key, "verify", body)
        json.dump(response, out, indent=2)
        out.write("\n")
    return response

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("demo", "prepare", "review", "live"))
    p.add_argument("--input", default=str(HERE/"sample-vendors.csv"))
    p.add_argument("--vendor-id")
    p.add_argument("--response-file")
    p.add_argument("--execute", action="store_true")
    a = p.parse_args(argv)
    if a.command == "demo":
        for ref in load_rows(HERE/"sample-vendors.csv"):
            display(ref, read_response(HERE/"fixtures"/(ref+".json")), "synthetic_offline")
        return
    if not a.vendor_id:
        p.error("Select one --vendor-id")
    if a.command == "live" and not (a.execute and a.response_file):
        p.error("One real verification requires --execute and a new --response-file outside the repository")
    if a.command != "live" and a.execute:
        p.error("--execute is only valid for live")
    if a.command == "live":
        src = Path(a.input).expanduser().resolve()
        if src == ROOT or ROOT in src.parents:
            p.error("Live mode requires your own vendor CSV outside this public repository")
    try:
        body = body_for(a.input, a.vendor_id)
        if a.command == "prepare":
            print(json.dumps(body, indent=2))
        elif a.command == "review":
            if not a.response_file:
                p.error("Supply an existing --response-file")
            display(a.vendor_id, read_response(a.response_file), "user_supplied_response")
        else:
            data = execute_one(body, os.getenv("RAPIDAPI_HOST", ""),
                               os.getenv("RAPIDAPI_KEY", ""), a.response_file)
            display(a.vendor_id, data, "one_live_request")
            print("Response saved locally. Review original evidence. Do not share or commit it.", file=sys.stderr)
    except (ValueError, OSError, RuntimeError, TypeError, AttributeError, KeyError, http.client.HTTPException) as error:
        # Never print credentials, business data, raw HTTP bodies, or arbitrary paths.
        print("Not completed: "+type(error).__name__+
              ". No automatic retry. Inspect the local input, plan and any reserved output file.", file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
