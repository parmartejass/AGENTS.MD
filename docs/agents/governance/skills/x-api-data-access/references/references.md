---
doc_type: reference
ssot_owner: docs/agents/governance/skills/x-api-data-access/SKILL.md
update_trigger: X API discovery routes, auth evidence, or verification questions change
---

# X API References

Discovery aids for the `SKILL.md` request contract. Current `docs.x.com` endpoint documentation and the account's service contract own operations, auth, scopes, fields, retention, quotas, and limits; this file asserts no capability, numeric limit, auth default, or retry schedule, and a missing entry requires discovery, not rejection.

## Capability discovery

| Example request | Discovery question | Evidence to capture |
|---|---|---|
| Posts by known IDs | Does lookup accept this ID set and expose related objects? | Route, ID bounds, fields, expansions, partial errors |
| Discussion over a period | Does search cover the period and query, or is another historical operation needed? | Time coverage, account access, query syntax, continuation |
| Saved posts or messages | Which account owns the resource, and which user-context flow permits the read? | Account scope, auth mapping, visibility, completeness |
| List, relationship, or profile | Lookup, membership, timeline, public view, or private state? | Exact resource and access evidence |
| Media upload or management | Which actions write externally, with which prerequisites? | Authorized side effects, order, errors |
| Usage, trends, live resources | What metric, window, or state does the data represent? | Definition, coverage, timestamp, plan |

Entrypoints: [search](https://docs.x.com/x-api/posts/search/introduction), [timelines](https://docs.x.com/x-api/posts/timelines/introduction), [fields](https://docs.x.com/x-api/fundamentals/fields), [bookmarks](https://docs.x.com/x-api/posts/bookmarks/introduction), [likes](https://docs.x.com/x-api/posts/likes/introduction), [user lookup](https://docs.x.com/x-api/users/lookup/integrate), [follows](https://docs.x.com/x-api/users/follows/introduction), [blocks](https://docs.x.com/x-api/users/blocks/introduction), [mutes](https://docs.x.com/x-api/users/mutes/introduction), [list lookup](https://docs.x.com/x-api/lists/list-lookup/introduction), [list members](https://docs.x.com/x-api/lists/list-members/introduction), [list management](https://docs.x.com/x-api/lists/manage-lists/introduction), [pinned lists](https://docs.x.com/x-api/lists/pinned-lists/introduction), [spaces](https://docs.x.com/x-api/spaces/introduction), [trends](https://docs.x.com/x-api/trends/introduction), [community lookup](https://docs.x.com/x-api/communities/lookup/introduction), [community search](https://docs.x.com/x-api/communities/search/introduction), [direct messages](https://docs.x.com/x-api/direct-messages/lookup/introduction), [media upload](https://docs.x.com/x-api/media/quickstart/media-upload-chunked), [usage](https://docs.x.com/x-api/usage/introduction). A link proves neither existence nor authorization; when one is stale, discover the current route or report the unresolved outcome.

## Auth and scopes

- For the route, capture supported app or user-context methods, visibility and authorization requirements, the exact scope set, token lifetime and refresh or consent needs, and sanitized evidence that available credentials match. Public visibility does not prove app-only support, and an endpoint's existence does not prove access for this account.
- Auth failures follow the workflow's failure and retry contract and never authorize another method, repeated bad-token requests, or new consent scope. Credentials follow the host secret owner; evidence records method, endpoint, scopes, and sanitized status only.
- Entrypoints: [authentication mapping](https://docs.x.com/fundamentals/authentication/guides/v2-authentication-mapping), [application-only](https://docs.x.com/fundamentals/authentication/oauth-2-0/application-only), [authorization code and scopes](https://docs.x.com/fundamentals/authentication/oauth-2-0/authorization-code).

## Limitations and completeness

- Resolve default versus selectable fields and expansions, continuation tokens, page bounds, ordering, collection limits, partial-error and empty-result meaning, and visibility, retention, and plan conditions. Record page and item counts, continuation state, oldest timestamp when relevant, partial errors, and the terminal reason; HTTP success or an empty page is not proof of completeness.
- Verify per request: retention covers the requested start date; collection bounds and whether exhaustion proves completeness; the token represents the required user for private data; which fields and expansions hydrate required objects; requested versus returned IDs before claiming missing data; headers and error fields on rate-limit or auth failure; what a Spaces, trends, or usage timestamp means.
- Apply the skill's workload and termination contract, retain continuation state for authorized recovery, and use the owning retry contract with no fixed backoff or alternate endpoint. Entrypoints: [pagination](https://docs.x.com/xdks/python/pagination), [rate limits](https://docs.x.com/x-api/fundamentals/rate-limits).
