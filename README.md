# AgentVerify V4 integration examples

**Verify information before an AI agent acts.**

AgentVerify returns structured business identity evidence, conflicts and confidence
signals for developers building AI agents, automation and vendor-onboarding workflows.

## Try the verification-to-review workflow offline

See how an application can route a completed, conflicting, unknown or incomplete
V4 response to a review queue without making a real API request.

```bash
python3 workflow_demo.py
python3 workflow_demo.py --self-test
```

The data is synthetic (not actual company evidence). All routes require human
review; none authorize a business, approve a supplier or trigger an external action.
The example uses only Python's standard library.

When ready, [try the BASIC plan on RapidAPI](https://rapidapi.com/txagentverify/api/agentverify)
and select **0.4.0**. The existing Python, JavaScript and n8n examples explain
how to make an explicitly authorized request.

[Ask an integration question](https://github.com/jaranda210/agentverify-examples/issues/new?template=integration-question.md)
if you need a workflow-specific example. Do not include secrets or customer data.

## Choose your workflow

- **Vendor intake in Python:** [New vendor-onboarding starter](vendor-review/README.md) -- CSV preparation, offline evidence-review demo, and an explicit single-verification option.
- **n8n:** [Importable review workflow](n8n/README.md) -- process synthetic or previously obtained responses.
- **API access:** [AgentVerify on RapidAPI](https://rapidapi.com/txagentverify/api/agentverify) -- choose version 0.4.0 and check the current plan limits before running real requests.

Try the examples offline first; no account, API key, or verification credits are needed for the synthetic demonstrations.

## Get started

1. Open [AgentVerify on RapidAPI](https://rapidapi.com/txagentverify/api/agentverify).
2. Select version **0.4.0** explicitly; the older 0.2.0 release remains the
   marketplace's Current version as of this documentation snapshot.
3. Subscribe to the BASIC plan to explore the API with five verification credits/month.
4. Copy the host and your own API key from RapidAPI's generated request for V4.
   Never copy a private provider gateway secret. These examples do not use one.

| Plan | Monthly price | Verifications/month | RapidAPI requests/month | Discovery |
|---|---:|---:|---:|---|
| BASIC | $0 | 5 | 10 | No |
| PRO | $49 | 100 | 150 | No |
| ULTRA | $99 | 100 shared | 150 | Yes |

Plan settings are the owner-confirmed December 20, 2026 snapshot; check the
marketplace for current limits. HTTP requests and verification credits are separate.

## Run locally

Python 3.10+ or Node.js 18+; no third-party dependencies.

```bash
python3 example.py demo
node example.mjs demo
```

The demo is synthetic and runs offline. It makes no API calls.

To make your own explicit live request, supply your generated RapidAPI hostname
(e.g. the value of X-RapidAPI-Host in the V4 snippet; do not include https:// or a path).
In Bash, enter the key without echoing it:

```bash
read -rp 'RapidAPI host: ' RAPIDAPI_HOST
read -rsp 'RapidAPI key: ' RAPIDAPI_KEY; echo
export RAPIDAPI_HOST RAPIDAPI_KEY
```

Choose **one** language. Usage consumes a marketplace HTTP request but does not
debit a verification; verify consumes a request and may debit a verification.
Check your own plan before using --execute.

```bash
python3 example.py usage --execute
python3 example.py verify --execute --name 'Example Business LLC' --city Austin --state TX
# OR
node example.mjs usage --execute
node example.mjs verify --execute 'Example Business LLC' Austin TX
```

Replace the example business with a business you are authorized to evaluate.
The examples never automatically retry or submit Discovery requests. ULTRA
customers may use `operation: "discovery"` with the same verification method
if supported by their subscription. Discovery shares the ULTRA verification quota.

## Public V4 contract

- `POST /v4/verify`: `name`, `city`, `state`, `operation: "standard"`.
- `GET /v4/usage`: authenticated subscriber allowance and usage.

The verification response wraps its assessment in `job.result` when
`job.state` is `complete`. Possible assessment outcomes include PROCEED,
CAUTION, REVIEW and UNKNOWN. See the actual response and source evidence.

A useful integration pattern is to gather business identity evidence, inspect
conflicts and uncertainty, then route the record to a reviewer when necessary.
A PROCEED signal is not proof of legitimacy, active licensing, insurance,
compliance or authorization to take irreversible action. Do not use these
examples to make consequential final decisions automatically.

See [n8n integration](n8n.md) for a no-code outline.

## Troubleshooting

- 401/403: select V4, check the subscription and use the generated RapidAPI headers.
- 429: check both allowances. Do not automatically retry.
- 5xx, incomplete or uncertain evidence: review before retrying. Use the same
  idempotency key for the same logical request if supported by the actual contract.
- The examples intentionally do not expose internal provider routes or credentials.

## Development and support

```bash
python3 -m unittest -v test_example.py
node --test test_example.mjs
```

Tests use mocked responses. No real subscriber transaction or live verification
is performed by these tests. Public-tier acceptance has not been independently
live-tested as of the December 20, 2026 release documentation.

Feedback: open an issue in this repository. Account and billing questions:
txagentverify@yahoo.com.

These standalone client examples are MIT-licensed; the hosted API and its
implementation are not included or licensed by this repository.

## n8n business verification review tutorial

- [Import the tested offline workflow](n8n/AgentVerify-n8n-tutorial-final.json)
- [Step-by-step setup and offline tests](n8n/README.md)

Practice classifying AgentVerify V4 response evidence and producing a prioritized human review worklist. No API key is needed for the synthetic demo. Live AgentVerify requests require a separately configured account; see the V4 instructions above.


<!-- agentverify-quickstart-v1 -->

## Start here

AgentVerify V4 (0.4.0) is now the current marketplace version.

- [Developer Quick Start](QUICKSTART.md)
- [AgentVerify on RapidAPI](https://rapidapi.com/txagentverify/api/agentverify)
- [n8n Tutorial](n8n/README.md)
- [Integration Support](https://github.com/jaranda210/agentverify-examples/issues)
