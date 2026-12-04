---
name: x-api-data-access
description: Use for X API retrieval or integration, such as finding posts, exporting bookmarks, inspecting profiles or messages, or managing resources, when the task requires resolving authentication, request shape, pagination, and access limits through official endpoint contracts.
---

# X API Data Access

Translate the requested data or action into a verified X API contract. In a governed repository, apply its resolved `AGENTS.md` and `Orchestration.md`; this skill supplies X-specific discovery and request mechanics only.

## Source authority
Current `docs.x.com` documentation and the account's service contract own operations, auth, scopes, fields, pagination, retention, and quotas; the entrypoints below are discovery aids, and a link proves neither existence nor authorization. Classify the actual action and side effects: "export my bookmarks" raises account ownership and visibility, "find discussion about this topic" raises search scope and time coverage. App-only bearer, OAuth 2.0 PKCE, and OAuth 1.0a are discovery cases per route, never a flow chosen from memory.

## Request contract
Before implementation or execution, resolve and record:
- requested data or action, account and resource scope, and authorized side effects;
- endpoint, method, source URL, and verification date;
- supported auth flow and required scopes for that endpoint and account;
- fields, expansions, and response and error shape;
- pagination, continuation, workload bounds, and termination;
- rate, retention, and plan constraints, with any unresolved access outcome.

A locally unlisted capability requires authoritative discovery; missing or conflicting evidence yields an explicit unsupported or unresolved outcome with correction guidance, never guessing or alternate auth. Public visibility does not prove app-only support; auth failures never authorize another method, repeated bad-token requests, or new consent scope.

The contract MUST also answer, per applicable route and with source and date: does the requested start date fall within retention and the account's history access; do collection bounds make continuation exhaustion prove completeness; does the token represent the required user, and can visibility (protected accounts, private lists, messages) reduce results; which fields and expansions hydrate authors and media, and how are unresolved joins reported; which headers and error fields explain rate-limit or auth failures, and does the flow and scope match the exact read or write; and what a Spaces, trends, or usage timestamp means. Fewer items than expected MUST be reconciled against requested IDs, partial errors, bounds, and visibility before claiming missing source data or an API defect.

Entrypoints: [search](https://docs.x.com/x-api/posts/search/introduction), [timelines](https://docs.x.com/x-api/posts/timelines/introduction), [fields](https://docs.x.com/x-api/fundamentals/fields), [bookmarks](https://docs.x.com/x-api/posts/bookmarks/introduction), [user lookup](https://docs.x.com/x-api/users/lookup/integrate), [lists](https://docs.x.com/x-api/lists/list-lookup/introduction), [direct messages](https://docs.x.com/x-api/direct-messages/lookup/introduction), [media upload](https://docs.x.com/x-api/media/quickstart/media-upload-chunked), [usage](https://docs.x.com/x-api/usage/introduction), [authentication mapping](https://docs.x.com/fundamentals/authentication/guides/v2-authentication-mapping), [pagination](https://docs.x.com/xdks/python/pagination), [rate limits](https://docs.x.com/x-api/fundamentals/rate-limits); when one is stale, discover the current route.

## Execution evidence
Requests MUST consume the resolved contract and collect page and item counts, continuation state, the oldest returned timestamp when relevant, auth method and scopes without credential values, partial errors, requested versus returned IDs, and the stop reason; HTTP success or an empty page does not establish complete retrieval. Credentials, retries, and external actions stay governed by the host contract; this skill adds no permission or retry default. When execution is in scope, verify one bounded authorized request and a failure path; planning-only tasks report execution as unverified.
