# Vendor onboarding: Python human-review starter

**Start with a vendor record, obtain structured business identity evidence, and route the evidence for human review.** This is a small, dependency-free US business intake example for procurement, supplier onboarding and workflow developers. It is not an automated vendor approval system.

## 1. Try it without an API key

From this repository's root (Python 3.10+):

```bash
python3 vendor-review/review.py demo
python3 vendor-review/review.py prepare --vendor-id demo-match
```

There are four fictional cases. The demo reads local synthetic JSON fixtures.
No requests, real checks or verification credits are used.

| Fictional case | Review lane |
|---|---|
| Favorable evidence | Standard human review |
| Conflicting information | Hold for conflict review |
| Unknown evidence | Hold for incomplete or uncertain evidence |
| Incomplete job | Hold for incomplete or uncertain evidence |

Even the favorable case stays pending a human decision. An assessment is not an authorization, licensing check, insurance certificate, or proof that a business is legitimate.

## 2. Integrate one authorized business record

- Open [AgentVerify on RapidAPI](https://rapidapi.com/txagentverify/api/agentverify).
- Select version **0.4.0** explicitly. The older 0.2.0 version remains Current in the owner-confirmed listing snapshot.
- Check the current BASIC plan and its separate verification and HTTP request allowances. The December 20, 2026 snapshot offered five verifications/month on BASIC.
- Use the V4 generated request's exact RapidAPI hostname and your own subscriber key. Never use a private provider credential.
- Create a CSV outside this public repository with exactly the header `vendor_id,name,city,state`. Use a unique short ID and an authorized US business record, not the fictional examples.
- Your own CSV may contain sensitive data. Keep it out of public issues, commits, and shared logs.

```bash
read -rp 'RapidAPI V4 host: ' RAPIDAPI_HOST
read -rsp 'Your RapidAPI key: ' RAPIDAPI_KEY; echo
export RAPIDAPI_HOST RAPIDAPI_KEY
mkdir -p "$HOME/private-agentverify"
chmod 700 "$HOME/private-agentverify"

# Prepare a selected record without sending a request.
# Replace vendor-001 with your actual vendor_id:
python3 vendor-review/review.py prepare \
  --input "$HOME/private-agentverify/vendors.csv" --vendor-id vendor-001
```

After checking your plan, intentionally make **one** standard verification. This may consume a verification and a marketplace request. Never run this against a fictional sample to learn whether a real company exists.

```bash
python3 vendor-review/review.py live --execute \
  --input "$HOME/private-agentverify/vendors.csv" --vendor-id vendor-001 \
  --response-file "$HOME/private-agentverify/vendor-001-response.json"
unset RAPIDAPI_KEY RAPIDAPI_HOST
```

The live mode has no automatic retry, bulk loop, or Discovery request. It reserves a new private output file outside the repository before sending. If the request fails, the file may be empty or incomplete; inspect the response and the plan before deciding whether a retry is appropriate. The original response is saved locally for independent evidence review. Treat it as sensitive.

## 3. Review a previously obtained response

```bash
python3 vendor-review/review.py review \
  --input "$HOME/private-agentverify/vendors.csv" --vendor-id vendor-001 \
  --response-file "$HOME/private-agentverify/vendor-001-response.json"
```

Review mode is offline and does not establish that the response belongs to the selected ID. Confirm the original request, returned identity, sources and conflicts before any decision. The review lane is a local example, not an official AgentVerify assessment or a substitute for human review. The code never approves, rejects or blocks a vendor on its own.

## 4. Tests and support

```bash
python3 -m unittest discover -s vendor-review -p test_review.py -v
```

The tests use synthetic responses and a mocked single request. No subscriber-tier acceptance, purchase, revenue or live verification has been tested by these tests.

Need help? Open an [integration question](https://github.com/jaranda210/agentverify-examples/issues/new/choose) with a synthetic or redacted example (never include credentials, actual vendor information, or raw live responses).

[AgentVerify API plans and V4 activation](https://rapidapi.com/txagentverify/api/agentverify) · [n8n offline tutorial](../n8n/README.md)
