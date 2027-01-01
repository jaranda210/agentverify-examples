# n8n workflow outline (manual configuration)

This outline uses the public version 0.4.0 contract. It is not an exported,
live-tested n8n workflow, and does not require a hosted n8n subscription.

1. Start with a Manual Trigger. Add business name, city and state as input fields.
2. Configure a local HTTP Request node using the exact V4 RapidAPI Host from
   your generated request. Use POST to /v4/verify. Store your X-RapidAPI-Key
   in n8n credentials, not in an exported workflow. Set X-RapidAPI-Host to
   the same generated host; set Content-Type to application/json.
3. Send a JSON object containing name, city, state and operation set to standard.
   Map the business fields from your input node.
4. Keep retries disabled. A manual run may consume a verification credit and
   a marketplace HTTP request. Use a single test record only after checking
   your plan. Do not schedule bulk verification by default.
5. After a successful response, inspect job.state. If complete, inspect
   job.result.status, confidence, evidence and conflicts. Otherwise route
   to an error or review branch. Do not turn UNKNOWN into a negative finding.
6. Send records with conflicts or uncertain evidence to human review.
   Even a PROCEED result is not authorization for a consequential action.
7. Optionally use a separate manually triggered GET /v4/usage node with
   the same credentials to inspect quota availability. This consumes an
   HTTP request but does not debit a verification.

See [AgentVerify on RapidAPI](https://rapidapi.com/txagentverify/api/agentverify)
and explicitly select version 0.4.0. For BASIC, start with five available
verification credits per month and check the marketplace limits.

## Ready-to-import offline tutorial

The [tested n8n review tutorial](n8n/README.md) is available separately from this manual HTTP configuration outline. It processes synthetic or previously obtained V4 responses and makes no live requests.
