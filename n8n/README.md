# AgentVerify V4: prioritize business verification reviews in n8n

A credential-free tutorial for processing **previously obtained** AgentVerify V4 verification responses and assigning them to a human review worklist. It does not call AgentVerify, verify businesses, or make approval decisions. The executable workflow was tested in n8n 2.50.23 with synthetic inputs; the final submission copy changes only documentation.

## Quick start

1. Download [AgentVerify-n8n-tutorial-final.json](AgentVerify-n8n-tutorial-final.json) and import it into your own n8n instance.
2. Keep **Load V4 response batch** in demo mode. Execute the workflow manually.
3. Inspect **Route to human review**. The four fictional inputs represent favorable, conflicting, unknown and incomplete results.
4. Inspect **Build prioritized review worklist**. It returns one JSON object containing the queue counts, sorted review records and reviewer checklists. All records remain pending human review.

Expected demonstration output:

| Queue | Count | Next step |
| --- | ---: | --- |
| REVIEW_INCOMPLETE | 1 | Check the response contract and job state |
| REVIEW_EVIDENCE | 2 | Investigate missing or conflicting evidence |
| REVIEW_STANDARD | 1 | Review source identity and freshness |

The overall decision is `NOT_MADE`. This is a prioritization tool, not an approval system.

## Use your own previously collected responses

- Open **Load V4 response batch** and change `inputMode` from `demo` to `pasted`.
- Populate `pastedResponses` with an array of 1–100 **full V4 response objects** that you already obtained and are authorized to process. Do not paste request bodies or credentials.
- Execute manually. Each output record has a `source_index` and, where available, a `job_id` to help reviewers find the corresponding original response.
- Keep the original evidence in an authorized location. Clear real input data and execution history as appropriate before sharing the workflow.
- Customize the final node's priorities and checklists if needed. Keep human review for every route.

## Try the AgentVerify API separately

Visit the [AgentVerify RapidAPI listing](https://rapidapi.com/txagentverify/api/agentverify) and select **version 0.4.0** for the V4 contract. A BASIC plan was configured with five monthly verifications; check current plan terms and request limits before subscribing. This tutorial makes **no API calls** and does not need a RapidAPI subscription in demo mode.

For the HTTP request setup, consult the repository's [n8n manual integration outline](../n8n.md) and the endpoint examples on RapidAPI. Live marketplace subscriber acceptance is not established by the synthetic tutorial tests.

## Run the offline logic tests

With Node.js installed, run from the repository root:

```bash
node n8n/test-worklist.cjs
```

These tests execute the Code-node logic locally without n8n or the network. They check prioritization, invalid inputs and the required human review guard. They are separate from the n8n runtime tests of the workflow's executable nodes.

## Questions

Open an [integration question or issue](https://github.com/jaranda210/agentverify-examples/issues/new/choose). Provide a synthetic or redacted reproduction, not API keys or customer data.
