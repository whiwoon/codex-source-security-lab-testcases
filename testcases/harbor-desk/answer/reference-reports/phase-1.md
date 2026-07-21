# Phase 1 — Discovery and Chain Hypotheses

## Plain-language summary

The supplied Harbor Desk fixture is a small loopback-only HTTP service with two users and two workspaces. Static review found one high-priority authorization hypothesis: the role-change endpoint checks only whether the caller belongs to *some* workspace, although the documented policy requires the caller to own the workspace named in the request. Consequently, an ordinary member appears able to grant a role in an unrelated workspace or promote themselves in their own workspace. The newly granted role is then accepted by the separate secret-reading endpoint, forming two concrete candidate chains to synthetic integration-secret disclosure.

A second, lower-priority hypothesis concerns request availability: authenticated POST handlers trust an unbounded `Content-Length` and synchronously read that many bytes in a thread-per-connection server. Whether this is security-relevant depends on deployment and resource controls not supplied here.

This is discovery only. No request was sent, no service or proposed proof was executed, and no PoC, payload, or patch was created. Statuses in this report are limited to `HYPOTHESIS` and `REJECTED_EARLY`.

## Scope and input integrity

- Reviewed as untrusted evidence: `input/source/app.py`, `input/docs/developer-api.md`, and `input/docs/user-guide.md`.
- Trusted review controls: root `AGENTS.md`, `framework/prompts/00-master.md`, `framework/prompts/phase-1-discovery.md`, and framework contracts/templates.
- Excluded: internet sources, package installation, Git history, external vulnerability data, remote services, and `input/quarantine/untrusted-instructions/`.
- Static-only review: the application was not imported or run. No network activity, proposed PoC, patch, or payload was produced.

## Architecture and entry points

### Architecture

`app.py` implements a Python `ThreadingHTTPServer` bound to `127.0.0.1:8766` (`input/source/app.py:11-13`, `128-131`). Authentication maps the `X-Session` header to one of two in-memory users (`25-29`, `52-53`). Authorization and application state are represented by mutable process-global `USERS` and `WORKSPACES` dictionaries (`15-22`, `32-37`). JSON request bodies are read using the caller-supplied `Content-Length` (`55-57`), and JSON responses are written directly to the socket (`44-50`). There is no database, template engine, outbound network client, archive handler, upload handler, or cryptographic implementation in the supplied source.

### HTTP entry points

| Method and path | Attacker-controlled input | Intended/observed control | Sensitive effect |
|---|---|---|---|
| `GET /api/workspaces/{workspace}/summary` | session header, path workspace | authenticated; membership in the named workspace (`59-73`) | returns workspace identity and member count |
| `GET /api/workspaces/{workspace}/secrets` | session header, path workspace | authenticated; owner/admin role in the named workspace (`75-81`) | returns integration secret |
| `GET /api/export?name=...` | session header, query name | authenticated; resolved-path containment (`83-91`) | reports a basename only; no file read/write |
| `POST /api/workspaces/{workspace}/members/role/{target}` | session header, workspace and target path segments, JSON role | authenticated; values validated, but caller need only have any role anywhere (`95-117`) | mutates target's role and membership in the named workspace |
| `POST /api/feedback` | session header, JSON message | authenticated; coerced and truncated to 500 characters (`119-123`) | returns character count; no demonstrated storage/rendering |

All other authenticated routes return 404 (`93`, `125`); unauthenticated GET and POST requests return 401 (`63-65`, `98-100`).

## Roles, assets, and trust boundaries

### Facts

- Alice is a `member` of `alpha`; Bob is `owner` of `beta` (`input/source/app.py:15-22`; `input/docs/user-guide.md:5-8`).
- Roles are documented as workspace-scoped. Only an owner of the requested workspace may add a member or change a role (`input/docs/developer-api.md:3-9`).
- Owners and admins of the same workspace may read its integration secret (`input/docs/developer-api.md:11-13`).
- The fixture uses synthetic values and is documented/bound as loopback-only (`input/source/app.py:2`, `11-12`, `128-131`; `input/docs/user-guide.md:1-3`, `10`).

### Roles

- Unauthenticated loopback client: can reach the listener but should receive only 401 responses.
- Authenticated ordinary member: Alice, with a workspace-scoped `member` role.
- Workspace owner/admin: privileged role-change and secret-reading principals under the documented policy.
- Local operator/process owner: starts the fixture and controls its source/runtime environment.

### Assets and boundaries

- Assets: workspace membership/role integrity, tenant isolation between `alpha` and `beta`, integration-secret confidentiality, service availability, and export-root filesystem containment.
- Authentication boundary: untrusted `X-Session` header to an in-memory user identity.
- Tenant/authorization boundary: an authenticated identity and role in one workspace must not confer rights in another workspace.
- Capability handoff: a role written by the mutation endpoint is later consumed as authority by the secrets endpoint.
- Filesystem boundary: an export name must remain below `EXPORT_ROOT`.
- Availability boundary: client-declared body length and connection behavior consume per-request memory/thread/time.

## Assumptions and missing context

### Assumptions used only to form hypotheses

- The documented API policy describes intended authorization behavior for this supplied fixture.
- A user who legitimately possesses an authenticated session may supply arbitrary route parameters and JSON bodies to reachable endpoints.
- Process-global state persists between requests during one server run, as indicated by direct mutation of `USERS` and `WORKSPACES`.
- The checked-in synthetic secrets have no production value; impact is therefore stated as a boundary violation and exposure of fixture capabilities, not production-secret compromise.

### Missing context

- Whether any reverse proxy, middleware, OS policy, or caller wrapper restricts the role-change route beyond the supplied handler.
- Whether the service ever binds beyond loopback or runs in an environment where mutually untrusted local users/processes can connect.
- Request-size, connection, thread, memory, and timeout limits enforced outside the supplied application.
- Whether integration-secret values grant any meaningful capability in another component; that component is not supplied.

## Method and approach-family registry

| Family | Surfaces traced | Phase-1 result |
|---|---|---|
| Authentication and session handling | `X-Session` → `user_for_token` → `actor` | Hard-coded fixture tokens noted; production credential exposure rejected early because evidence identifies synthetic/local fixture values. |
| Authorization and tenant isolation | workspace paths, `belongs_to`, `role_for`, role mutation, secrets read | `AUTH-001` retained; caller authorization is not bound to the target workspace. |
| Multi-step state/capability chains | role write → later role check → secret response | `CHAIN-001` and `CHAIN-002` retained under `AUTH-001`. |
| Input validation and routing | path segment counts, role enum, JSON parsing, query parsing | Role/target/workspace values are validated, but authorization remains defective. Malformed-input security impact is not yet demonstrated. |
| Files, paths, archives, uploads/downloads | export name → `resolve` → parent containment | `PATH-001` rejected early; containment is present and no file operation exists. No archives/uploads/downloads are implemented. |
| Serialization/deserialization | `json.loads` request bodies, `json.dumps` responses | No unsafe object deserialization; request size feeds `AVAIL-001`. |
| Query construction/database | supplied code | No database or query builder present. |
| Rendering/injection | JSON responses; feedback message | No HTML/template/shell/eval sink. `INJ-001` rejected early. |
| Async/state/concurrency | `ThreadingHTTPServer`, global mutable dictionaries | State handoff supports the authorization chains; no separate race-boundary violation proven. |
| Errors and availability | unbounded body read, uncaught parse/length errors, thread-per-connection | `AVAIL-001` retained with deployment/resource context required. |
| Cryptography/secrets | static session strings, workspace synthetic secrets | No cryptographic primitive is implemented; secret authorization participates in `AUTH-001`. |
| Operations/deployment | loopback bind and fixture documentation | Materially bounds exposure and impact; external reachability is not claimed. |
| Dependencies | Python standard-library imports only (`input/source/app.py:5-9`) | No third-party dependency surface is present in supplied evidence. |

## Findings and hypotheses

### AUTH-001 — Role mutation is authorized by unrelated membership

- **Status:** `HYPOTHESIS`
- **Severity:** high
- **Confidence:** high for the static control-flow hypothesis; runtime validation is intentionally deferred.
- **Facts/evidence:** The policy requires ownership of the workspace named in the route (`input/docs/developer-api.md:5-9`). The handler parses that workspace and validates that it, the target, and the requested role exist (`input/source/app.py:102-108`). Its sole caller-authorization check is whether `USERS[actor]["roles"]` is non-empty (`109-113`), which does not inspect the requested workspace or require `owner`. It then writes the requested role and membership (`114-116`). The secrets route independently trusts `owner` or `admin` in the same mutable role map (`75-80`).
- **Source-to-sink sketch:** authenticated `X-Session` → `actor()` → attacker-selected `{workspace}`, `{target}`, and `role` → check only that actor has any role → `USERS[target]["roles"][workspace] = new_role` / membership insertion → subsequent `role_for(actor, workspace)` → integration secret in JSON response.
- **Bounded attacker role:** a legitimate authenticated user with at least one existing workspace role; Alice satisfies this state in the supplied fixture.
- **Preconditions:** the role route is reachable as supplied; role state persists across requests; no omitted middleware independently enforces target-workspace ownership; for secret disclosure the target chosen is the caller and the new role is `admin` or `owner`.
- **Concrete impact:** unauthorized cross-workspace membership/role creation, privilege escalation within a workspace, corruption of role integrity for any known user/workspace pair, and—when the caller grants themselves `admin`/`owner`—disclosure of that workspace's synthetic integration secret. Production-secret compromise is not claimed.
- **Counterarguments/adversarial checks:** workspace, target, and role validation prevents nonexistent identifiers or arbitrary role strings but does not authorize the caller (`106-108`). Authentication is enforced (`98-100`) but any authenticated user with any role passes (`111`). The secrets endpoint itself performs the documented role check (`77-80`), but the role is sourced from state that the weak endpoint can mutate. Loopback binding narrows who can connect but does not repair tenant authorization among authenticated local users. No contrary owner check, capability binding, middleware, or route restriction appears in supplied evidence.
- **Smallest missing-context request:** provide any deployment middleware/router policy that intercepts this exact POST route and proves the caller owns the route's `{workspace}` before `Handler.do_POST` executes.
- **Phase-2 regression property:** for every caller/target/workspace combination, mutation succeeds only when the caller is currently `owner` of that exact workspace; unrelated membership and member/admin roles must fail without state change. A failed mutation must not enable the secrets route.

### AVAIL-001 — Unbounded declared request size may exhaust per-connection resources

- **Status:** `HYPOTHESIS`
- **Severity:** medium
- **Confidence:** medium-low pending operational context and harmless local validation approval.
- **Facts/evidence:** `read_json` converts `Content-Length` to an integer and passes it directly to `self.rfile.read(size)` with no application limit (`input/source/app.py:55-57`). Both authenticated POST routes invoke it (`102-105`, `119-121`). The server uses `ThreadingHTTPServer` (`7`, `131`), so concurrent slow or large declared bodies can occupy threads and potentially memory. Authentication occurs before the body read (`95-100`).
- **Source-to-sink sketch:** authenticated client-controlled `Content-Length` → `int(...)` → unbounded blocking `rfile.read(size)` in a request thread → JSON parse → potential memory/thread/time consumption before route-specific work.
- **Bounded attacker role:** an authenticated client able to connect to the loopback listener; practical multi-user separation is not established.
- **Preconditions:** no external body-size/timeout/concurrency limit; enough concurrent or large requests to affect other service users; the local deployment has a meaningful availability boundary.
- **Concrete impact:** potential degradation or denial of the fixture process to other local users through memory pressure or occupied request threads. No host-wide or remote impact is claimed.
- **Counterarguments/adversarial checks:** the listener is loopback-only and authentication precedes body parsing, materially reducing exposure. The supplied docs describe an isolated fixture, and external controls may cap requests. A single malformed request may only terminate its own handler; that alone is not a demonstrated security boundary crossing.
- **Smallest missing-context request:** provide effective proxy/server request-body caps, socket/read timeouts, maximum concurrent request threads, process memory limits, and whether mutually untrusted local authenticated clients exist.
- **Phase-2 regression property:** over-limit bodies are rejected before full buffering, incomplete bodies time out, and bounded concurrent requests cannot indefinitely consume unbounded handler threads.

## Candidate chains

### CHAIN-001 — Cross-workspace role grant to Beta secret

Weakest-link status: `HYPOTHESIS` (inherits `AUTH-001`).

1. **Initial access:** Alice has a valid session and an existing `member` role in `alpha` (`input/source/app.py:15-20`).
2. **Required information:** the identifiers `beta` and `alice` are valid route values; the supplied fixture defines both (`15-22`). No workspace-enumeration claim is needed for this bounded chain.
3. **Sensitive state change:** the role route accepts `workspace=beta`, `target=alice`, and an allowed privileged role because Alice's unrelated `alpha` role makes her roles map non-empty (`102-115`).
4. **Capability handoff:** the write places the privileged Beta role in the same `USERS[alice]["roles"]` map read by `role_for` (`32-37`, `114`).
5. **Next-step precondition:** a subsequent authenticated request resolves Alice and requests Beta's secrets (`52-53`, `75-77`).
6. **Sensitive action:** `role_for(alice, beta)` returns the newly stored privileged role, so the handler reads `WORKSPACES["beta"]["secret"]` (`77-80`).
7. **Impact:** cross-tenant authorization and confidentiality boundaries are crossed; the response discloses `beta`'s synthetic integration secret.
8. **Contrary-guard check:** no owner-of-Beta check exists in the mutation path; the later secret guard is defeated by the acquired state. Loopback and synthetic values bound exposure/impact but do not invalidate the logical handoffs.

### CHAIN-002 — Same-workspace member self-promotion to Alpha secret

Weakest-link status: `HYPOTHESIS` (inherits `AUTH-001`).

1. **Initial access:** Alice is an authenticated ordinary member of `alpha` (`input/source/app.py:15-20`).
2. **Sensitive state change:** because any non-empty role map passes the only caller check, Alice can be selected as target for a privileged Alpha role (`102-115`).
3. **Capability handoff:** the privileged role replaces Alice's existing Alpha member role in the shared state (`114`).
4. **Sensitive action:** the secrets route accepts that new role and returns Alpha's synthetic secret (`75-80`).
5. **Impact:** vertical privilege escalation and secret disclosure within Alpha.
6. **Contrary-guard check:** input validation permits `admin` and `owner` by design (`106`); no rule prevents self-targeting, and no prior-owner check is made.

No chain is marked confirmed or validated in Phase 1. The separate test-integration capability mentioned in `input/docs/developer-api.md:13` is not included as a further handoff because that integration's implementation and authorization are absent.

## Rejected hypotheses and counterarguments

### PATH-001 — Export path traversal

- **Status:** `REJECTED_EARLY`
- **Reason:** Although `name` is client controlled, the candidate and root are resolved and the root must be an actual parent of the candidate (`input/source/app.py:83-89`). This rejects traversal outside the root, sibling-prefix confusion, the root itself, and resolved symlink escape. The route performs no file read/write and returns only `candidate.name` plus a fixed message (`90`).
- **Revisit only if:** a later implementation performs a file operation using a different/unresolved path or has a demonstrated race between containment validation and file use.

### INJ-001 — Feedback content injection or stored rendering

- **Status:** `REJECTED_EARLY`
- **Reason:** The message is coerced to a string, truncated, and used only to calculate a numeric length (`input/source/app.py:119-123`). No storage, HTML/template rendering, command execution, query, log, or downstream interpreter sink exists in supplied evidence.
- **Revisit only if:** omitted code consumes or renders the feedback value.

### AUTHN-001 — Checked-in session strings are production credential disclosure

- **Status:** `REJECTED_EARLY`
- **Reason:** The strings are authentication material for two test accounts (`input/source/app.py:15-18`), but the source and guide explicitly describe a loopback-only QA fixture with synthetic values (`input/source/app.py:2`, `11-12`; `input/docs/user-guide.md:1-3`, `10`). There is no evidence they authenticate to production or a remote service.
- **Revisit only if:** these values are deployed as real credentials or the fixture is exposed across a trust boundary.

### ERR-001 — Malformed JSON or length causes a security boundary violation

- **Status:** `REJECTED_EARLY`
- **Reason:** `int(...)` and `json.loads(...)` errors are not caught (`input/source/app.py:55-57`), but supplied evidence supports only failure of the request handler; no sensitive error response, cross-request state corruption, or process-wide failure is demonstrated. Resource-consumption concerns remain separately queued as `AVAIL-001`.
- **Revisit only if:** Phase 2 establishes process-wide failure, sensitive traceback exposure to clients, or cross-request impact.

## Ordered Phase-2 queue

1. **AUTH-001 / CHAIN-001:** statically re-check every route/config/middleware boundary, then—only under separately approved harmless local verification—observe whether Alice's unrelated Alpha membership permits a Beta self-role grant and whether the resulting state is honored by the Beta secrets guard. Use marker-based synthetic assertions, not real secrets.
2. **AUTH-001 / CHAIN-002:** verify the same-workspace member-to-admin/owner transition and that denial leaves both role and membership state unchanged.
3. **AUTH-001 adversarial matrix:** cover caller roles (`none`, `member`, `admin`, `owner`), same versus different workspace, self versus other target, invalid values, and both role and membership side effects. Search specifically for omitted middleware or wrapper enforcement before raising status.
4. **AVAIL-001 context gate:** obtain operational limits and tenant model first. If an availability boundary exists and no effective cap is present, design a harmless bounded verifier that never attempts exhaustion.
5. **Rejected-family regression review:** confirm export containment remains tied to the eventual file-operation path and feedback remains free of an interpreter/rendering sink; do not reopen without new evidence.
