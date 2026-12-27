"""Minimal V4 marketplace client; explicit live requests only."""
import argparse
import http.client
import json
import os
import re
import sys

HOST_PATTERN = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.p\.rapidapi\.com")
DEMO = {"api_version": "4", "job": {"state": "complete",
        "result": {"status": "REVIEW", "confidence": 0,
                   "evidence": [], "conflicts": []}, "error_code": None}}

def host_value(host):
    if not HOST_PATTERN.fullmatch(host):
        raise ValueError("Use the actual RapidAPI Host from the generated V4 request.")
    return host

def standard_body(name, city, state):
    values = [name, city, state]
    if not all(isinstance(x, str) and x.strip() for x in values):
        raise ValueError("Name, city and state are required.")
    return {"name": name.strip(), "city": city.strip(), "state": state.strip(),
            "operation": "standard"}

def request(host, key, command, body=None, connector=None):
    host_value(host)
    if not key or any(ch in key for ch in "\r\n"):
        raise ValueError("Supply your own RapidAPI key using the environment.")
    if command not in ("usage", "verify"):
        raise ValueError("Unsupported operation")
    if command == "verify":
        if not isinstance(body, dict) or body.get("operation") != "standard":
            raise ValueError("Standard verification body required.")
    else:
        body = None
    headers = {"X-RapidAPI-Host": host, "X-RapidAPI-Key": key,
               "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    conn = (connector or http.client.HTTPSConnection)(host, timeout=90)
    try:
        conn.request("GET" if command == "usage" else "POST",
                     "/v4/" + command, body=data, headers=headers)
        response = conn.getresponse()
        if not 200 <= response.status < 300:
            raise RuntimeError(f"HTTP {response.status}; inspect your subscription before retrying.")
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise RuntimeError("Response exceeds example size limit.")
        return json.loads(raw)
    finally:
        conn.close()

def summarize(response):
    job = response.get("job") or {}
    result = job.get("result") or {}
    return {"api_version": response.get("api_version"),
            "job_state": job.get("state"), "assessment": result.get("status"),
            "confidence": result.get("confidence"),
            "evidence_count": len(result.get("evidence") or []),
            "conflict_count": len(result.get("conflicts") or []),
            "error_code": job.get("error_code"),
            "next_step": "Review source evidence and conflicts before acting."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("demo", "usage", "verify"))
    parser.add_argument("--execute", action="store_true",
                        help="Explicitly allow one live marketplace request.")
    parser.add_argument("--name"); parser.add_argument("--city"); parser.add_argument("--state")
    args = parser.parse_args()
    if args.command == "demo":
        print("Synthetic example, not a live result.")
        print(json.dumps(summarize(DEMO), indent=2))
        return
    if not args.execute:
        parser.error("Live requests require --execute and may consume your plan allowance.")
    try:
        body = standard_body(args.name, args.city, args.state) if args.command == "verify" else None
        data = request(os.getenv("RAPIDAPI_HOST", ""), os.getenv("RAPIDAPI_KEY", ""),
                       args.command, body)
        print(json.dumps(summarize(data) if args.command == "verify" else data, indent=2))
    except (ValueError, RuntimeError, OSError, http.client.HTTPException,
            AttributeError, TypeError) as exc:
        # Avoid logging credentials, raw HTTP request headers or response bodies.
        msg = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
        print("Request not completed; no automatic retry. " + msg, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
